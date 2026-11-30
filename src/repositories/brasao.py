"""Acesso à API GraphQL do Brasão (Mercafacil).

O texto das operações fica em `BrasaoQueries` (src/queries/brasao.py). Este módulo envia as
requisições, trata os erros GraphQL e converte as respostas nos modelos de `src/models/`.

- As operações autenticadas (carrinho, pedidos e listas) recebem o `token` do `login`, enviado
  como `Authorization: Bearer`. Quem chama obtém e renova o token (ver `src/tools/session.py`);
  uma resposta de token recusado (`UNAUTHENTICATED` ou `invalid_token`) vira `AuthenticationError`.
- `create_order` (`CreateCartOrder`) envia o pedido de verdade e não tem volta pela API: ela só
  é chamada pela tool `create_order`, depois da confirmação do usuário (ver CLAUDE.md).
"""

import math
import re
import unicodedata
import uuid
from difflib import SequenceMatcher
from itertools import pairwise
from typing import Literal

import httpx
from mcp.server.mcpserver.utilities.logging import get_logger
from pydantic import ValidationError

from src.models.brasao import (
    Address,
    BrasaoProduct,
    Cart,
    CartItem,
    CheckoutSummary,
    ClubSale,
    DeliveryOption,
    DeliveryOptions,
    DeliveryType,
    OrderCreated,
    OrderDetail,
    OrderItem,
    OrderPage,
    OrderSummary,
    PaymentMethod,
    PaymentMethods,
    ScheduleDay,
    ShoppingList,
    ShoppingListItem,
    ShoppingListPage,
    TimeRange,
    WholesalePrice,
)
from src.queries.brasao import BrasaoQueries

logger = get_logger(__name__)

GRAPHQL_ENDPOINT = "https://fed-gateway.mercafacil.com/graphql"
HEADERS = {
    "Content-Type": "application/json",
    "x-custom-origin": "brasao.com.br",
}

type SortBy = Literal[
    "RELEVANCE", "LOWER_PRICE", "HIGHER_PRICE", "ALPHABETICAL_ASC", "ALPHABETICAL_DESC"
]

STORES = {
    "avenida": "1",
    "centro": "2",
    "florais": "3",
    "village": "4",
    "efapi": "5",
    "palmital": "6",
    "belvedere": "7",
    "maodevaca": "8",
}

# Razão mínima do `SequenceMatcher` para duas palavras contarem como a mesma (erro de grafia).
# Nos casos reais: macarao/macarrao 0.93, requejao/requeijao 0.94, detergnte/detergente 0.95
# casam; macarao/acafrao 0.86, macarao/maca 0.73, macarao/chimarao 0.67 e feijao/requeijao 0.67
# não casam. 0.85 deixaria "Açafrão" passar na busca por `macarao`; 0.90 separa os casos.
WORD_SIMILARITY = 0.90
MIN_TERM_WORD_LENGTH = 3
# Quantas letras a mais o termo pode ter sobre a palavra do nome e ainda casar por prefixo
# (o RSLP leva `abacaxis` a `abacaxil`, que casa com `abacaxi`). O plural já sai pelo RSLP;
# com 2, `melao` (de `melões`) casaria com "Mel".
MAX_PLURAL_SUFFIX = 1
# Redução de plural do RSLP, passo 0 (Orengo e Huyck, 2001), o mesmo que o
# `PortugueseMinimalStemmer` do Lucene usa; regras do `stemmers/rslp/step0.pt` do NLTK.
# Cada regra: sufixo, tamanho mínimo do radical que sobra, substituto e exceções. Vale a
# primeira regra, na ordem, cujo sufixo casa e cujo radical e exceções permitem.
# Diferenças do RSLP, para o termo digitado sem acento: as exceções ficam sem acento e são
# comparadas com a palavra sem acento (`lapis` segue o caminho de `lápis`); as regras `oes`,
# `aes` e `ois` (esta com as exceções de `is` que ela alcançaria) vêm logo depois da versão
# com acento, antes da regra genérica `s`, que deixaria `limoe`; e `pais` entra nas exceções
# de `ais` e `is`, que `país` com acento não alcança. `eis` sem acento já é do RSLP.
RSLP_PLURAL_RULES: tuple[tuple[str, int, str, frozenset[str]], ...] = (
    ("ns", 1, "m", frozenset()),
    ("ões", 3, "ão", frozenset()),
    ("oes", 3, "ao", frozenset()),
    ("ães", 1, "ão", frozenset({"maes"})),
    ("aes", 1, "ao", frozenset({"maes"})),
    ("ais", 1, "al", frozenset({"cais", "mais", "pais"})),
    ("éis", 2, "el", frozenset()),
    ("eis", 2, "el", frozenset()),
    ("óis", 2, "ol", frozenset()),
    ("ois", 2, "ol", frozenset({"pois", "depois", "dois"})),
    ("is", 2, "il", frozenset({
        "lapis", "cais", "mais", "crucis", "biquinis", "pois", "depois", "dois", "leis",
        "pais",
    })),
    ("les", 3, "l", frozenset()),
    ("res", 3, "r", frozenset({"arvores"})),
    ("s", 2, "", frozenset({
        "alias", "pires", "lapis", "cais", "mais", "mas", "menos", "ferias", "fezes",
        "pesames", "crucis", "gas", "atras", "moises", "atraves", "conves", "es", "pais",
        "apos", "ambas", "ambos", "messias", "depois",
    })),
)  # fmt: skip
# Palavras do termo que vão para a API mas não entram no filtro: o nome escreve a medida de
# outro jeito (`leite 1 litro` e "Leite Integral 1L"). Palavras com dígito também ficam fora,
# e as unidades de 1 e 2 letras (`l`, `kg`, `ml`) já saem pelo `MIN_TERM_WORD_LENGTH`.
UNIT_WORDS = frozenset(
    {
        "litro", "litros", "kilo", "quilo", "grama", "gramas", "unidade", "unidades",
        "pct", "pacote", "caixa",
    }
)  # fmt: skip


class AuthenticationError(ValueError):
    """A API recusou o token (ausente, inválido ou expirado)."""


async def _graphql(
    query: str, variables: dict | None = None, token: str | None = None
) -> dict:
    headers = dict(HEADERS)
    if token:
        headers["Authorization"] = f"Bearer {token}"

    async with httpx.AsyncClient() as client:
        response = await client.post(
            GRAPHQL_ENDPOINT,
            headers=headers,
            json={"query": query, "variables": variables or {}},
            timeout=15.0,
        )
    response.raise_for_status()
    return response.json()


def _is_auth_error(error: dict) -> bool:
    """`UNAUTHENTICATED` (sem token ou token recusado) ou `invalid_token` (assinatura inválida)."""
    code = str((error.get("extensions") or {}).get("code", "")).lower()
    return code == "unauthenticated" or "token" in code


def _raise_on_errors(data: dict, operation: str, prefix: str = "GraphQL error") -> None:
    errors = data.get("errors")
    if errors:
        if any(_is_auth_error(e) for e in errors):
            # Sem registrar o conteúdo: a resposta pode trazer rastros da requisição
            raise AuthenticationError(f"{prefix}: the access token was rejected")
        logger.error(f"{operation} error: {errors}")
        raise ValueError(f"{prefix}: {errors[0].get('message', 'Unknown error')}")


SITE_URL = "https://www.brasao.com.br"
# Teto inteiro enviado no filtro `price` da API, que exige os dois limites (ver `search_products`)
API_PRICE_CEILING = 1_000_000
# `id` da loja -> `slug`, preenchido na primeira busca (ver `_store_slug`).
_store_slugs: dict[str, str] = {}


async def _store_slug(store_id: str) -> str | None:
    """Slug da loja, que entra no link do produto; `None` se a loja não existir.

    Vem da query de lojas, lida uma vez e guardada em memória. Se a consulta falhar, devolve
    `None` sem guardar nada, para a busca seguir sem link e tentar de novo na próxima.
    """
    if not _store_slugs:
        try:
            stores = await list_stores()
        except (httpx.HTTPError, ValueError, AttributeError) as exc:
            logger.warning(f"_store_slug: não leu as lojas ({type(exc).__name__})")
            return None
        _store_slugs.update({str(s["id"]): s["slug"] for s in stores if s.get("slug")})
    return _store_slugs.get(store_id)


def _parse_product(p: dict, store_slug: str | None = None) -> BrasaoProduct:
    """Converte o produto da API; `link` só sai com o slug da loja e o `modelId`."""
    uom = p.get("unitOfMeasurement")
    link = (
        f"{SITE_URL}/{store_slug}/produto/m/{p['slug']}-{p['modelId']}"
        if store_slug and p.get("modelId") and p.get("slug")
        else None
    )
    price = float(p["price"])
    promo = float(p["priceWithDiscount"] or 0)
    has_discount = 0 < promo < price
    club = p.get("clubSale")
    return BrasaoProduct(
        id=str(p["id"]),
        model_id=str(p["modelId"]) if p.get("modelId") else None,
        name=p["name"],
        slug=p["slug"],
        image=p.get("image"),
        price=price,
        price_with_discount=promo if has_discount else None,
        discount=float(p["discount"]) if has_discount and p.get("discount") else None,
        effective_price=promo if has_discount else price,
        wholesale=[
            WholesalePrice(
                price=float(w["price"]), min_quantity=float(w["minimunQuantity"])
            )
            for w in p.get("wholesale") or []
        ],
        club_sale=ClubSale(
            min_quantity=club.get("minimunQuantity"),
            max_quantity=club.get("maximunQuantity"),
            discount=club.get("discount"),
            price=club.get("price"),
            price_with_discount=club.get("priceWithDiscount"),
            end_date=str(club["endDate"]) if club.get("endDate") else None,
        )
        if club
        else None,
        brand=p.get("brand"),
        department=p.get("department"),
        stock=p.get("stock"),
        weighable=p.get("weighable"),
        unit_of_measurement=uom["abbreviation"] if uom else None,
        link=link,
    )


def _tokens(text: str) -> list[str]:
    """Minúsculas, ainda com acento: as palavras alfanuméricas."""
    return re.findall(r"[^\W_]+", text.lower())


def _strip_accents(word: str) -> str:
    return unicodedata.normalize("NFKD", word).encode("ascii", "ignore").decode()


def _singular(word: str) -> str:
    """Plural do RSLP (`RSLP_PLURAL_RULES`), aplicado à palavra ainda com acento."""
    if not word.endswith("s"):
        return word
    plain = _strip_accents(word)
    for suffix, min_stem, replacement, exceptions in RSLP_PLURAL_RULES:
        if (
            word.endswith(suffix)
            and len(word) - len(suffix) >= min_stem
            and plain not in exceptions
        ):
            return word[: -len(suffix)] + replacement
    return word


# Grafias de uma mesma palavra que nenhuma regra iguala, já sem acento e no singular; o valor
# é a grafia usada nos nomes do catálogo do Brasão (fonte: consulta, 29/11/2026).
SPELLING_VARIANTS: dict[str, str] = {
    "mucarela": "mussarela",
    "mozzarella": "mussarela",
    "mozarela": "mussarela",
    "muzarela": "mussarela",
    "muzzarela": "mussarela",
    "mussarella": "mussarela",
}


def _normalize_word(word: str) -> str:
    """Singular pelo RSLP, sem acento, grafia unificada e vogal final de gênero igualada."""
    word = _strip_accents(_singular(word))
    word = SPELLING_VARIANTS.get(word, word)
    if len(word) >= 4:
        # Gênero (`preta`/`preto`), que não é do RSLP: passo à parte, depois do plural. A
        # vogal final `a`/`o`, com ou sem o `s` que sobra das exceções, vira `o`.
        word = re.sub(r"[ao](s?)$", r"o\1", word)
    return word


def _term_words(search: str) -> list[str]:
    """Palavras do termo que entram no filtro: 3+ letras, sem dígito e fora das unidades.

    Saem ainda com acento, que o RSLP usa (`ões`, `éis`); `_matches_search` normaliza.
    """
    return [
        w
        for w in _tokens(search)
        if len(plain := _strip_accents(w)) >= MIN_TERM_WORD_LENGTH
        and not any(c.isdigit() for c in plain)
        and plain not in UNIT_WORDS
    ]


def _word_matches(term_word: str, name_word: str) -> bool:
    if name_word.startswith(term_word):
        return True
    extra = len(term_word) - len(name_word)
    if (
        len(name_word) >= MIN_TERM_WORD_LENGTH
        and 0 < extra <= MAX_PLURAL_SUFFIX
        and term_word.startswith(name_word)
    ):
        return True
    return SequenceMatcher(None, term_word, name_word).ratio() >= WORD_SIMILARITY


def _matches_search(term_words: list[str], product_name: str) -> bool:
    """Cada palavra do termo casa com alguma palavra do nome (ou com duas coladas)."""
    name_words = _tokens(product_name)
    # `cocacola` precisa casar com "Coca Cola": inclui também as duplas de palavras vizinhas
    candidates = name_words + [a + b for a, b in pairwise(name_words)]
    # normaliza depois de colar, senão `cocacola` viraria `cocacolo` e "Coca Cola" `cococolo`
    candidates = [_normalize_word(c) for c in candidates]
    terms = [_normalize_word(t) for t in term_words]
    return all(any(_word_matches(t, c) for c in candidates) for t in terms)


def _parse_cart(raw: dict) -> Cart:
    items = [
        CartItem(
            id=str(item["id"]),
            product_id=str(item["product"]["id"]),
            name=item["product"]["name"],
            quantity=item["quantity"],
            price=float(item["price"]),
            discount=float(item["discount"])
            if item.get("discount") is not None
            else None,
        )
        for item in raw.get("cartItems", [])
    ]
    return Cart(
        consumer_id=str(raw["consumerId"]) if raw.get("consumerId") else None,
        store_id=str(raw["storeId"]) if raw.get("storeId") else None,
        subtotal=float(raw["subTotal"]) if raw.get("subTotal") is not None else None,
        total=float(raw["cartTotalValue"])
        if raw.get("cartTotalValue") is not None
        else None,
        quantity_of_items=raw.get("quantityOfItems"),
        items=items,
    )


async def list_stores() -> list[dict]:
    """Lojas exibidas na home, com endereço e modalidades de entrega."""
    data = await _graphql(BrasaoQueries.LIST_STORES)
    stores = data.get("data", {}).get("stores", [])
    logger.info(f"list_stores: found {len(stores)} stores")
    return stores


async def search_products(
    search: str,
    store_id: str = "1",
    page: int = 1,
    page_size: int = 20,
    sort_by: SortBy = "RELEVANCE",
    department_id: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
) -> list[BrasaoProduct]:
    """Produtos de uma loja que casam com `search`, já convertidos em `BrasaoProduct`.

    A API é tolerante demais e devolve itens sem relação com o termo. Depois da paginação, o
    produto só fica se cada palavra do termo (com 3+ letras, sem dígito e fora de `UNIT_WORDS`)
    casar com uma palavra do nome; por isso uma página pode vir com menos itens que
    `page_size`. Se o filtro removeria tudo, devolve a lista da API sem filtro. A faixa
    `min_price`/`max_price` vale sobre o `effective_price` e também é aplicada depois da
    paginação, sem essa volta: fora da faixa, o produto sai.
    """
    # O filtro `price` da API usa o preço cheio e só vale com os dois limites inteiros e maiores
    # que zero: com decimal ou zero é ignorado sem erro, e com um limite só dá 400. Por isso a
    # faixa é aplicada aqui sobre o `effective_price`, e a API recebe só o piso arredondado para
    # baixo (seguro, pois o preço cheio nunca é menor que o efetivo) com um teto que não corta.
    price_filter = None
    if min_price is not None and math.floor(min_price) >= 1:
        price_filter = {
            "minimumPrice": math.floor(min_price),
            "maximumPrice": API_PRICE_CEILING,
        }

    variables = {
        "storeId": store_id,
        "page": page,
        "pageSize": page_size,
        "search": search,
        "sortBy": sort_by,
        "departmentId": department_id,
        "price": price_filter,
    }
    data = await _graphql(BrasaoQueries.SEARCH_PRODUCTS, variables)
    result = data.get("data", {}).get("ecommerceProducts", {})
    store_slug = await _store_slug(store_id)
    products = [_parse_product(p, store_slug) for p in result.get("products", [])]
    api_count = len(products)

    term_words = _term_words(search)
    filtered = [p for p in products if _matches_search(term_words, p.name)]
    if term_words and filtered:
        products = filtered
    if min_price is not None or max_price is not None:
        products = [
            p
            for p in products
            if (min_price is None or p.effective_price >= min_price)
            and (max_price is None or p.effective_price <= max_price)
        ]
    removed = api_count - len(products)
    logger.info(
        f"search_products('{search}'): {len(products)}/{result.get('records', 0)} "
        f"returned (page {page}); filter removed {removed} of {api_count}"
    )
    return products


async def list_departments(store_id: str = "1") -> list[dict]:
    """Departamentos de uma loja, com os subdepartamentos em `children`."""
    data = await _graphql(BrasaoQueries.LIST_DEPARTMENTS, {"id": store_id})
    departments = data.get("data", {}).get("store", {}).get("departments", [])
    logger.info(f"list_departments(store={store_id}): {len(departments)} departments")
    return departments


async def get_cart(store_id: str, token: str) -> Cart:
    """Carrinho do usuário autenticado na loja."""
    data = await _graphql(BrasaoQueries.CART, {"storeId": store_id}, token=token)
    _raise_on_errors(data, "get_cart")
    return _parse_cart(data.get("data", {}).get("cart", {}) or {})


async def add_or_update_cart_item(
    product_id: str, quantity: float, store_id: str, token: str
) -> None:
    """Define a quantidade do produto no carrinho; 0 remove o item."""
    variables = {
        "data": {
            "productId": product_id,
            "quantity": quantity,
            "storeId": store_id,
        }
    }
    data = await _graphql(
        BrasaoQueries.ADD_OR_UPDATE_CART_ITEM_V2, variables, token=token
    )
    _raise_on_errors(data, "add_to_cart")
    logger.info(
        f"add_to_cart: product {product_id} x{quantity} added to store {store_id} cart"
    )


async def set_cart_item_remarks(
    item_id: str, remarks: str, store_id: str, token: str
) -> dict:
    """Grava a observação de um item do carrinho e devolve a resposta da API."""
    variables = {
        "data": {
            "itemId": item_id,
            "remarks": remarks,
            "storeId": store_id,
        }
    }
    data = await _graphql(BrasaoQueries.SET_CART_ITEM_REMARKS, variables, token=token)
    _raise_on_errors(data, "set_item_remark")
    logger.info(f"set_item_remark: item {item_id} remark set")
    return data.get("data", {}).get("setCartItemRemarks", {})


async def login(username: str, password: str) -> dict:
    """Autentica o usuário e devolve o resultado cru do `login` (`accessToken` e `consumer`).

    Não registra usuário nem senha em log.
    """
    data = await _graphql(
        BrasaoQueries.LOGIN, {"username": username, "password": password}
    )
    errors = data.get("errors")
    if errors:
        raise ValueError(f"Login failed: {errors[0].get('message', 'Unknown error')}")
    return data.get("data", {}).get("login", {})


def _parse_order_summary(raw: dict) -> dict:
    store = raw.get("store") or {}
    return {
        "id": str(raw["id"]),
        "status": raw["orderStatus"],
        "created_date": raw.get("createdDate"),
        "scheduled_date": raw.get("scheduledDate"),
        "delivery_type": raw.get("deliveryType"),
        "store_name": store.get("name"),
        "quantity_items": raw.get("quantityItems"),
        "total": raw.get("orderTotalValue"),
    }


async def list_orders(token: str, page: int = 1, page_size: int = 10) -> OrderPage:
    """Página do histórico de pedidos, do mais novo ao mais antigo, sem os itens."""
    variables = {"page": page, "pageSize": page_size}
    data = await _graphql(BrasaoQueries.ORDERS, variables, token=token)
    _raise_on_errors(data, "list_orders")
    result = data.get("data", {}).get("orders") or {}
    orders = [
        OrderSummary(**_parse_order_summary(o)) for o in result.get("results", [])
    ]
    logger.info(f"list_orders: page {page}, {len(orders)} orders")
    return OrderPage(
        page=result.get("page", page), pages=result.get("pages", 0), orders=orders
    )


async def get_order(order_id: str, token: str) -> OrderDetail:
    """Pedido com todos os itens."""
    data = await _graphql(
        BrasaoQueries.ORDER_DETAILS, {"orderId": order_id}, token=token
    )
    _raise_on_errors(data, "get_order")
    raw = data.get("data", {}).get("order")
    if not raw:
        raise ValueError(f"Order '{order_id}' not found")
    items = [
        OrderItem(
            name=i["name"],
            quantity=i["quantity"],
            price=i.get("price"),
            product_id=str(i["product"]["id"]) if i.get("product") else None,
        )
        for i in raw.get("orderItems", [])
    ]
    logger.info(f"get_order: order {order_id}, {len(items)} items")
    return OrderDetail(
        **_parse_order_summary(raw),
        shipping_cost=raw.get("shippingCost"),
        scheduled_start=raw.get("initialScheduledTime"),
        scheduled_end=raw.get("finalScheduledTime"),
        remarks=raw.get("remarks"),
        items=items,
    )


async def list_shopping_lists(token: str) -> list[ShoppingList]:
    """Listas de compras da conta, com a contagem de itens."""
    data = await _graphql(BrasaoQueries.SHOPPING_LISTS, token=token)
    _raise_on_errors(data, "list_shopping_lists")
    lists = [
        ShoppingList(
            id=str(s["id"]), name=s["name"], item_count=len(s.get("items") or [])
        )
        for s in data.get("data", {}).get("shoppingLists") or []
    ]
    logger.info(f"list_shopping_lists: {len(lists)} lists")
    return lists


async def get_shopping_list(
    shopping_list_id: str,
    token: str,
    store_id: str = "1",
    page: int = 1,
    page_size: int = 50,
) -> ShoppingListPage:
    """Itens de uma lista, com o produto na loja `store_id`."""
    variables = {
        "shoppingListId": shopping_list_id,
        "storeId": store_id,
        "page": page,
        "pageSize": page_size,
    }
    data = await _graphql(BrasaoQueries.SHOPPING_LIST_DETAILS, variables, token=token)
    _raise_on_errors(data, "get_shopping_list")
    result = data.get("data", {}).get("shoppingListItems") or {}
    store_slug = await _store_slug(store_id)
    items = [
        ShoppingListItem(
            model_id=str(i["modelId"]),
            checked=bool(i.get("checked")),
            product=_parse_product(i["product"], store_slug)
            if i.get("product")
            else None,
        )
        for i in result.get("items", [])
    ]
    logger.info(f"get_shopping_list: list {shopping_list_id}, {len(items)} items")
    return ShoppingListPage(records=result.get("records", len(items)), items=items)


async def create_shopping_list(name: str, token: str) -> ShoppingList:
    """Cria uma lista de compras vazia."""
    data = await _graphql(
        BrasaoQueries.CREATE_SHOPPING_LIST, {"name": name}, token=token
    )
    _raise_on_errors(data, "create_shopping_list")
    created = data.get("data", {}).get("createShoppingList") or {}
    logger.info(f"create_shopping_list: list {created.get('id')} created")
    return ShoppingList(id=str(created["id"]), name=created["name"], item_count=0)


async def add_item_to_shopping_list(
    shopping_list_id: str, model_id: str, token: str
) -> str:
    """Inclui o produto (pelo `modelId`) só na lista indicada; devolve o `success` da API."""
    variables = {"modelId": model_id, "shoppingListIds": [shopping_list_id]}
    data = await _graphql(
        BrasaoQueries.SYNC_ITEM_TO_SHOPPING_LISTS, variables, token=token
    )
    _raise_on_errors(data, "add_to_shopping_list")
    logger.info(
        f"add_to_shopping_list: model {model_id} added to list {shopping_list_id}"
    )
    return data.get("data", {}).get("syncItemToShoppingLists", {}).get("success", "")


async def remove_item_from_shopping_list(
    shopping_list_id: str, model_id: str, token: str
) -> str:
    """Tira o produto (pelo `modelId`) da lista indicada; devolve o `success` da API."""
    variables = {"shoppingListId": shopping_list_id, "modelIds": [model_id]}
    data = await _graphql(
        BrasaoQueries.DELETE_SHOPPING_LIST_ITEMS, variables, token=token
    )
    _raise_on_errors(data, "remove_from_shopping_list")
    logger.info(
        f"remove_from_shopping_list: model {model_id} removed from list {shopping_list_id}"
    )
    return data.get("data", {}).get("deleteShoppingListItems", {}).get("success", "")


# --- Fechamento da compra (endereço, entrega, pagamento e pedido) ---


def _float(value: float | str | None) -> float | None:
    return float(value) if value is not None else None


def _parse_address(raw: dict) -> Address:
    city = raw.get("city") or {}
    return Address(
        id=str(raw["id"]),
        street=raw.get("street"),
        number=raw.get("number"),
        complement=raw.get("complement"),
        neighborhood=raw.get("neighborhood"),
        city=city.get("name"),
        state=(city.get("state") or {}).get("federativeUnit"),
        postal_code=raw.get("postalCode"),
        main=raw.get("main"),
    )


async def list_addresses(token: str) -> list[Address]:
    """Endereços da conta, sem coordenadas."""
    data = await _graphql(BrasaoQueries.ADDRESSES, token=token)
    _raise_on_errors(data, "list_addresses")
    raw = (data.get("data", {}).get("me") or {}).get("addresses") or []
    addresses = [_parse_address(a) for a in raw]
    logger.info(f"list_addresses: {len(addresses)} addresses")
    return addresses


async def _main_address_id(token: str) -> str:
    """`id` do endereço principal (ou do único endereço) da conta."""
    addresses = await list_addresses(token)
    main = [a for a in addresses if a.main] or (
        addresses if len(addresses) == 1 else []
    )
    if not main:
        raise ValueError(
            "No main address on the account: pass address_id (see list_addresses())"
        )
    return main[0].id


def _parse_schedule_days(raw: list[dict] | None) -> list[ScheduleDay]:
    return [
        ScheduleDay(
            date=day["date"],
            time_ranges=[
                TimeRange(
                    id=str(r["id"]),
                    from_time=r["fromTime"],
                    to_time=r["toTime"],
                    price=_float(r.get("price")),
                    disabled=bool(r.get("disabled")),
                )
                for r in day.get("scheduleTimeRanges") or []
            ],
        )
        for day in raw or []
    ]


def _parse_delivery_options(raw: list[dict] | None) -> list[DeliveryOption]:
    return [
        DeliveryOption(
            id=str(d["id"]),
            name=d["name"],
            shipping_price=_float(d.get("deliveryPrice")),
            minimum_order=_float(d.get("minOrderPrice")),
            warning=d.get("warningMessage"),
            dates=_parse_schedule_days(d.get("scheduleDates")),
        )
        for d in raw or []
    ]


async def _delivery_schedule(
    store_id: str, address_id: str, token: str
) -> list[DeliveryOption]:
    variables = {"storeId": store_id, "addressId": address_id}
    data = await _graphql(BrasaoQueries.DELIVERY_SCHEDULE, variables, token=token)
    _raise_on_errors(data, "get_delivery_options")
    schedule = data.get("data", {}).get("cartDeliverySchedule") or {}
    return _parse_delivery_options(schedule.get("deliveries"))


async def _pickup_schedule(store_id: str, token: str) -> list[ScheduleDay]:
    data = await _graphql(
        BrasaoQueries.CART_PICK_UP_SCHEDULE, {"storeId": store_id}, token=token
    )
    _raise_on_errors(data, "get_delivery_options")
    schedule = data.get("data", {}).get("cartPickUpSchedule") or {}
    return _parse_schedule_days(schedule.get("scheduleDates"))


async def get_delivery_options(
    store_id: str, address_id: str | None, token: str
) -> DeliveryOptions:
    """Tipos de entrega da loja, com os horários de entrega (no endereço) e de retirada."""
    address_id = address_id or await _main_address_id(token)
    data = await _graphql(
        BrasaoQueries.CART_DELIVERY_TYPES,
        {"storeId": store_id, "addressId": address_id},
        token=token,
    )
    _raise_on_errors(data, "get_delivery_options")
    raw_types = (data.get("data", {}).get("cartDeliveryTypes") or {}).get(
        "deliveryTypes"
    ) or []
    types = [
        DeliveryType(
            type=t["deliveryType"],
            minimum_order=_float(t.get("minPrice")),
            delivers_address=t.get("deliversAddress"),
        )
        for t in raw_types
    ]
    offered = {t.type: t for t in types}
    delivery_options: list[DeliveryOption] = []
    if "DELIVERY" in offered and offered["DELIVERY"].delivers_address is not False:
        delivery_options = await _delivery_schedule(store_id, address_id, token)
    pickup_dates: list[ScheduleDay] = []
    pickup_note = None
    if "PICK_UP" in offered:
        try:
            pickup_dates = await _pickup_schedule(store_id, token)
        except AuthenticationError:
            raise
        except ValueError as exc:
            # A API só lê a agenda de retirada com um endereço já gravado no carrinho
            logger.warning(f"get_delivery_options: pick-up schedule failed ({exc})")
            pickup_note = (
                f"Pick-up windows could not be read: {exc}. Save the pick-up type first "
                "with set_delivery(delivery_type='pickup') without time_range_id: it "
                "returns the windows."
            )
    logger.info(
        f"get_delivery_options(store={store_id}): {len(types)} types, "
        f"{len(delivery_options)} delivery options"
    )
    return DeliveryOptions(
        address_id=address_id,
        types=types,
        delivery_options=delivery_options,
        pickup_dates=pickup_dates,
        pickup_note=pickup_note,
    )


def _require_open_range(days: list[ScheduleDay], time_range_id: str) -> None:
    for day in days:
        for time_range in day.time_ranges:
            if time_range.id == time_range_id:
                if time_range.disabled:
                    raise ValueError(
                        f"Time range '{time_range_id}' is not available "
                        "(disabled): choose another from get_delivery_options()"
                    )
                return
    raise ValueError(
        f"Time range '{time_range_id}' not found: use an id from get_delivery_options()"
    )


async def get_consumer_name(token: str) -> str:
    """Nome do consumidor da conta, usado como recebedor padrão."""
    data = await _graphql(BrasaoQueries.CONSUMER_NAME, token=token)
    _raise_on_errors(data, "get_consumer_name")
    name = (data.get("data", {}).get("me") or {}).get("name")
    if not name:
        raise ValueError("The account has no name: pass receiver_name")
    return name


async def set_delivery(
    delivery_type: Literal["delivery", "pickup"],
    time_range_id: str | None,
    address_id: str | None,
    delivery_option_id: str | None,
    receiver_name: str | None,
    store_id: str,
    token: str,
) -> dict:
    """Grava no carrinho o tipo de entrega, o horário e o recebedor.

    A entrega confere o horário na agenda antes de gravar; a retirada grava o tipo e só depois
    confere o horário, porque a agenda de retirada só é lida com o tipo gravado (observado:
    recusa com o carrinho em DELIVERY). Sem `address_id`, usa o endereço principal (ou o
    único); sem `delivery_option_id`, a entrega só vale se o endereço tiver uma única opção.

    Retirada sem `time_range_id`: grava só o tipo `PICK_UP` e devolve as faixas lidas em
    seguida, para a tool ser chamada de novo com o horário. Na entrega o horário é obrigatório.
    """
    if time_range_id is None and delivery_type == "delivery":
        raise ValueError(
            "time_range_id is required for delivery: choose a window from "
            "get_delivery_options()"
        )
    if time_range_id is not None:
        receiver_name = receiver_name or await get_consumer_name(token)
    if delivery_type == "delivery":
        assert time_range_id is not None
        address_id = address_id or await _main_address_id(token)
        options = await _delivery_schedule(store_id, address_id, token)
        if delivery_option_id is None:
            if len(options) != 1:
                names = ", ".join(f"{o.id} ({o.name})" for o in options) or "none"
                raise ValueError(
                    "Pass delivery_option_id: the address has these delivery options: "
                    f"{names}"
                )
            delivery_option_id = options[0].id
        option = next((o for o in options if o.id == delivery_option_id), None)
        if option is None:
            raise ValueError(
                f"Delivery option '{delivery_option_id}' not found: "
                "use an id from get_delivery_options()"
            )
        _require_open_range(option.dates, time_range_id)
        type_variables = {
            "storeId": store_id,
            "deliveryType": "DELIVERY",
            "addressId": address_id,
        }
    else:
        address_id = address_id or await _main_address_id(token)
        type_variables = {
            "storeId": store_id,
            "deliveryType": "PICK_UP",
            "addressId": address_id,
        }

    data = await _graphql(
        BrasaoQueries.SAVE_CART_DELIVERY_TYPE, type_variables, token=token
    )
    _raise_on_errors(data, "set_delivery")
    if delivery_type == "pickup" and time_range_id is None:
        logger.info(f"set_delivery(store={store_id}): pickup type saved, no window yet")
        type_result = data.get("data", {}).get("saveCartDeliveryType") or {}
        pickup_dates: list[ScheduleDay] = []
        note = "Pick-up type saved. Call set_delivery again with a time_range_id below."
        try:
            pickup_dates = await _pickup_schedule(store_id, token)
        except AuthenticationError:
            raise
        except ValueError as exc:
            note = f"Pick-up type saved, but the windows could not be read: {exc}"
        return {
            "message": type_result.get("message"),
            "delivery_type": delivery_type,
            "address_id": address_id,
            "pickup_dates": [d.model_dump() for d in pickup_dates],
            "note": note,
        }
    if delivery_type == "pickup":
        assert time_range_id is not None
        _require_open_range(await _pickup_schedule(store_id, token), time_range_id)
    if delivery_type == "delivery":
        data = await _graphql(
            BrasaoQueries.SAVE_CART_DELIVERY_SCHEDULE,
            {
                "storeId": store_id,
                "addressId": address_id,
                "deliveryScheduleItemId": delivery_option_id,
                "timeRangeId": time_range_id,
                "receiverName": receiver_name,
            },
            token=token,
        )
        result = data.get("data", {}).get("saveCartDeliverySchedule") or {}
    else:
        data = await _graphql(
            BrasaoQueries.SAVE_CART_PICK_UP_SCHEDULE,
            {
                "storeId": store_id,
                "timeRangeId": time_range_id,
                "receiverName": receiver_name,
            },
            token=token,
        )
        result = data.get("data", {}).get("saveCartPickUpSchedule") or {}
    _raise_on_errors(data, "set_delivery")
    logger.info(f"set_delivery(store={store_id}): {delivery_type} saved")
    return {
        "message": result.get("message"),
        "delivery_type": delivery_type,
        "time_range_id": time_range_id,
        "address_id": address_id,
        "delivery_option_id": delivery_option_id,
        "receiver_name": receiver_name,
    }


async def list_payment_methods(store_id: str, token: str) -> PaymentMethods:
    """Formas de pagamento online e offline da loja; dos cartões salvos só a contagem."""
    data = await _graphql(
        BrasaoQueries.ALL_PAYMENT_METHODS, {"storeId": store_id}, token=token
    )
    _raise_on_errors(data, "list_payment_methods")
    result = data.get("data", {})
    online = result.get("cartOnlinePaymentMethods") or {}
    offline = result.get("cartOfflinePaymentMethods") or {}
    methods = PaymentMethods(
        offline=[
            PaymentMethod(
                id=str(m["id"]),
                name=m["name"],
                accepts_change=bool(m.get("acceptChange")),
            )
            for m in offline.get("paymentMethods") or []
        ],
        online=[
            PaymentMethod(id=str(m["id"]), name=m["name"])
            for m in online.get("paymentMethods") or []
        ],
        saved_cards_count=len(online.get("savedCards") or []),
    )
    logger.info(
        f"list_payment_methods(store={store_id}): {len(methods.offline)} offline, "
        f"{len(methods.online)} online"
    )
    return methods


async def set_offline_payment(
    payment_method_id: str, change_for: float, store_id: str, token: str
) -> dict:
    """Grava no carrinho um pagamento na entrega ou retirada (offline)."""
    if change_for < 0:
        raise ValueError("change_for cannot be negative")
    methods = await list_payment_methods(store_id, token)
    offline = next((m for m in methods.offline if m.id == payment_method_id), None)
    if offline is None:
        if any(m.id == payment_method_id for m in methods.online):
            raise ValueError(
                f"Payment method '{payment_method_id}' is online, which is not "
                "supported: choose an offline method from list_payment_methods()"
            )
        raise ValueError(
            f"Payment method '{payment_method_id}' not found: "
            "use an offline id from list_payment_methods()"
        )
    if change_for and not offline.accepts_change:
        raise ValueError(f"'{offline.name}' does not accept change: use change_for=0")
    variables = {
        "storeId": store_id,
        "paymentMethodId": payment_method_id,
        "changeFor": change_for,
    }
    data = await _graphql(
        BrasaoQueries.SAVE_CART_OFFLINE_PAYMENT_METHOD, variables, token=token
    )
    _raise_on_errors(data, "set_payment")
    logger.info(f"set_payment(store={store_id}): method {payment_method_id} saved")
    result = data.get("data", {}).get("saveCartOfflinePaymentMethod") or {}
    return {
        "message": result.get("message"),
        "payment_method_id": payment_method_id,
        "payment_method": offline.name,
        "change_for": change_for,
    }


async def set_cart_remarks(remarks: str, store_id: str, token: str) -> dict:
    """Grava a observação do pedido inteiro (a dos itens é `set_cart_item_remarks`)."""
    data = await _graphql(
        BrasaoQueries.SAVE_CART_REMARKS,
        {"storeId": store_id, "remarks": remarks},
        token=token,
    )
    _raise_on_errors(data, "set_order_remarks")
    logger.info(f"set_order_remarks(store={store_id}): remarks saved")
    result = data.get("data", {}).get("saveCartRemarks") or {}
    return {"message": result.get("message"), "remarks": remarks}


async def get_checkout_summary(store_id: str, token: str) -> CheckoutSummary:
    """Resumo do carrinho para o fechamento: entrega, horário, pagamento e totais."""
    data = await _graphql(
        BrasaoQueries.CHECKOUT_CART, {"storeId": store_id}, token=token
    )
    _raise_on_errors(data, "get_checkout_summary")
    raw = data.get("data", {}).get("cartV2") or {}
    address = raw.get("deliveryAddress")
    return CheckoutSummary(
        delivery_type=raw.get("deliveryType"),
        address=_parse_address(address) if address else None,
        scheduled_date=raw.get("scheduledDate"),
        scheduled_start=raw.get("initialScheduledTime"),
        scheduled_end=raw.get("finalScheduledTime"),
        delivery_time_range_id=_str_or_none(raw.get("deliveryScheduledTimeId")),
        pickup_time_range_id=_str_or_none(raw.get("pickUpScheduledTimeId")),
        receiver_name=raw.get("receiverName"),
        payment_type=raw.get("paymentType"),
        payment_method=raw.get("uponDeliveryPaymentMethod")
        or raw.get("onlinePaymentMethod"),
        change_for=_float(raw.get("changeFor")),
        remarks=raw.get("remarks"),
        quantity_of_items=_float(raw.get("quantityOfItems")),
        subtotal=_float(raw.get("subTotal")),
        shipping_cost=_float(raw.get("shippingCost")),
        total_with_shipping=_float(raw.get("checkOutTotalValueWithShipping")),
    )


def _str_or_none(value: str | int | None) -> str | None:
    return str(value) if value is not None else None


def _redact(text: str, secret: str | None) -> str:
    """Tira o `secret` (e a versão só com dígitos) de `text`."""
    if not secret:
        return text
    digits = re.sub(r"\D", "", secret)
    for variant in (secret, digits):
        if variant:
            text = text.replace(variant, "***")
    return text


def _check_ready_for_order(summary: CheckoutSummary, expected_total: float) -> None:
    """Recusa o pedido se o carrinho não está pronto ou o total mudou desde a confirmação."""
    if not summary.quantity_of_items:
        raise ValueError("The cart is empty: there is nothing to order")
    if summary.delivery_type is None:
        raise ValueError("Delivery type not set: use set_delivery() first")
    if summary.delivery_type == "DELIVERY":
        scheduled = summary.delivery_time_range_id
        if summary.address is None:
            raise ValueError("Delivery address not set: use set_delivery() first")
    else:
        scheduled = summary.pickup_time_range_id
    if scheduled is None:
        raise ValueError("Time window not set: use set_delivery() first")
    if summary.payment_type != "UPON_DELIVERY" or not summary.payment_method:
        raise ValueError(
            "Payment not set to pay on delivery/pick-up: use set_payment() first "
            "(online payment is not supported)"
        )
    total = summary.total_with_shipping
    if total is None:
        raise ValueError("The cart total is unavailable: check get_checkout_summary()")
    if abs(total - expected_total) > 0.01 + 1e-9:
        raise ValueError(
            f"The cart total is {total:.2f}, not the expected {expected_total:.2f}: "
            "show get_checkout_summary() to the user and ask them to confirm again"
        )


async def create_order(
    expected_total: float,
    receipt_document_no: str | None,
    store_id: str,
    token: str,
) -> OrderCreated:
    """Envia o pedido de verdade (`CreateCartOrder`), uma única vez.

    Antes lê o carrinho e recusa se não está pronto ou se o total difere de `expected_total`.
    A mutation não é repetida: um `AuthenticationError` dela vira `ValueError` (a API só o
    devolve antes de executar, e assim a sessão não refaz a chamada), e uma falha de rede ou
    resposta ilegível avisa que o pedido pode ter sido criado. O CPF sai de qualquer mensagem
    e log.
    """
    summary = await get_checkout_summary(store_id, token)
    _check_ready_for_order(summary, expected_total)
    variables = {
        "storeId": store_id,
        "sessionId": str(uuid.uuid4()),
        "card": None,
        "installments": None,
        "tokenizedCard": None,
        "paymentReservation": False,
        "alternativeLabel": False,
        "receiptAddress": summary.address.id if summary.address else None,
        "receiptDocumentNo": receipt_document_no,
    }
    try:
        data = await _graphql(BrasaoQueries.CREATE_CART_ORDER, variables, token=token)
    except (httpx.HTTPError, ValueError) as exc:
        logger.error(f"create_order: no usable response ({type(exc).__name__})")
        raise ValueError(
            f"The order request got no usable response ({type(exc).__name__}): the "
            "order may or may not have been placed. Check list_orders() before trying again"
        ) from exc
    try:
        errors = data.get("errors")
        if errors:
            if any(_is_auth_error(e) for e in errors):
                raise ValueError(
                    "The access token was rejected and the order was not placed: try again"
                )
            message = _redact(
                str(errors[0].get("message", "Unknown error")), receipt_document_no
            )
            logger.error(f"create_order error: {message}")
            raise ValueError(f"Order failed: {message}")
        result = (data.get("data") or {}).get("createCartOrder") or {}
        order_id = result.get("orderId")
        if not order_id:
            raise ValueError(
                "The API returned no order id: the order may or may not have been "
                "placed. Check list_orders() before trying again"
            )
        order = OrderCreated(order_id=str(order_id), message=result.get("message"))
    except (AttributeError, TypeError, KeyError, IndexError, ValidationError) as exc:
        logger.error(f"create_order: unexpected response shape ({type(exc).__name__})")
        raise ValueError(
            f"The order request got an unexpected response ({type(exc).__name__}): the "
            "order may or may not have been placed. Check list_orders() before trying again"
        ) from exc
    logger.info(f"create_order(store={store_id}): order {order.order_id} placed")
    return order
