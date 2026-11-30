"""Acesso à API GraphQL do Brasão (Mercafacil).

O texto das operações fica em `BrasaoQueries` (src/queries/brasao.py). Este módulo envia as
requisições, trata os erros GraphQL e converte as respostas nos modelos de `src/models/`.

- As operações de carrinho recebem o `token` do `login`, enviado como `Authorization: Bearer`.
- `CreateCartOrder` não está aqui de propósito: ela envia o pedido de verdade (ver CLAUDE.md).
"""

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


def _parse_product(p: dict) -> BrasaoProduct:
    uom = p.get("unitOfMeasurement")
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
    )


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
    """Produtos de uma loja que casam com `search`, já convertidos em `BrasaoProduct`."""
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
    products = [_parse_product(p) for p in result.get("products", [])]
    logger.info(
        f"search_products('{search}'): {len(products)}/{result.get('records', 0)} "
        f"returned (page {page})"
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
    product_id: str, quantity: int, store_id: str, token: str
) -> None:
    """Define a quantidade do produto no carrinho; 0 remove o item."""
    variables = {
        "data": {
            "productId": product_id,
            "quantity": quantity,
            "storeId": store_id,
        }
    }
    data = await _graphql(BrasaoQueries.ADD_OR_UPDATE_CART_ITEM, variables, token=token)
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
