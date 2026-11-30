"""Acesso à API GraphQL do Brasão (Mercafacil).

O texto das operações fica em `BrasaoQueries` (src/queries/brasao.py). Este módulo envia as
requisições, trata os erros GraphQL e converte as respostas nos modelos de `src/models/`.

- As operações de carrinho recebem o `token` do `login`, enviado como `Authorization: Bearer`.
- `CreateCartOrder` não está aqui de propósito: ela envia o pedido de verdade (ver CLAUDE.md).
"""

import re
import unicodedata
from difflib import SequenceMatcher
from itertools import pairwise
from typing import Literal

import httpx
from mcp.server.mcpserver.utilities.logging import get_logger

from src.models.brasao import BrasaoProduct, Cart, CartItem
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


def _raise_on_errors(data: dict, operation: str, prefix: str = "GraphQL error") -> None:
    errors = data.get("errors")
    if errors:
        logger.error(f"{operation} error: {errors}")
        raise ValueError(f"{prefix}: {errors[0].get('message', 'Unknown error')}")


SITE_URL = "https://www.brasao.com.br"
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
    return BrasaoProduct(
        id=str(p["id"]),
        model_id=str(p["modelId"]) if p.get("modelId") else None,
        name=p["name"],
        slug=p["slug"],
        image=p.get("image"),
        price=float(p["price"]),
        price_with_discount=float(p["priceWithDiscount"])
        if p.get("priceWithDiscount")
        else None,
        discount=float(p["discount"]) if p.get("discount") else None,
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
    `page_size`. Se o filtro removeria tudo, devolve a lista da API sem filtro.
    """
    price_filter = None
    if min_price is not None or max_price is not None:
        price_filter = {
            "minimumPrice": min_price,
            "maximumPrice": max_price,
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
