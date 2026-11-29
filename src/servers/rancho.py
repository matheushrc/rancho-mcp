"""
Rancho MCP — unified supermarket server.

Supported supermarkets: "brasao", "celeiro"

Adding a new supermarket
------------------------
1. Add its name to the `Supermarket` type alias.
2. Implement the relevant _<supermarket>_* private helpers below.
3. Add a case in each tool's router section.
"""

import sys
from pathlib import Path
from typing import Any, Literal, Never, cast

import httpx
from fuzzywuzzy import fuzz
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.utilities.logging import configure_logging, get_logger
from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.models.brasao import BrasaoProduct, Cart, CartItem
from src.models.celeiro import CeleiroProduct
from src.models.produto import UnitTypes
from src.utils import get_cookies

configure_logging(level="INFO")
logger = get_logger(__name__)

mcp = MCPServer(name="rancho")

type Supermarket = Literal["brasao", "celeiro"]
type BrasaoSortBy = Literal[
    "RELEVANCE", "PRICE_ASC", "PRICE_DESC", "NAME_ASC", "NAME_DESC"
]
type CeleiroOrderBy = Literal[
    "produto.preco:asc",
    "produto.preco:desc",
    "produto.nome:asc",
    "produto.nome:desc",
]


def _not_supported(supermarket: str, operation: str) -> Never:
    msg = (
        f"'{operation}' is not supported for supermarket '{supermarket}'. "
        "Supported supermarkets for this operation are listed in the tool docstring."
    )
    raise NotImplementedError(msg)


# ---------------------------------------------------------------------------
# Brasão helpers
# ---------------------------------------------------------------------------

_BRASAO_GRAPHQL = "https://fed-gateway.mercafacil.com/graphql"
_BRASAO_HEADERS = {
    "Content-Type": "application/json",
    "x-custom-origin": "brasao.com.br",
}


async def _brasao_graphql(
    query: str,
    variables: dict | None = None,
    token: str | None = None,
) -> dict:
    headers = dict(_BRASAO_HEADERS)
    if token:
        headers["Authorization"] = f"Bearer {token}"
    async with httpx.AsyncClient() as client:
        response = await client.post(
            _BRASAO_GRAPHQL,
            headers=headers,
            json={"query": query, "variables": variables or {}},
            timeout=15.0,
        )
    response.raise_for_status()
    return response.json()


def _brasao_parse_product(p: dict) -> BrasaoProduct:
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


async def _brasao_get_cart(store_id: str, token: str) -> Cart:
    query = """
    query Cart($storeId: ID!) {
      cart(storeId: $storeId) {
        consumerId storeId subTotal cartTotalValue quantityOfItems
        cartItems {
          id quantity price discount
          product { id name }
        }
      }
    }
    """
    data = await _brasao_graphql(query, {"storeId": store_id}, token=token)
    raw = data.get("data", {}).get("cart", {}) or {}
    items = [
        CartItem(
            id=str(item["id"]),
            product_id=str(item["product"]["id"]),
            name=item["product"]["name"],
            quantity=item["quantity"],
            price=float(item["price"]),
            discount=float(item["discount"]) if item.get("discount") else None,
        )
        for item in raw.get("cartItems", [])
    ]
    return Cart(
        consumer_id=str(raw["consumerId"]) if raw.get("consumerId") else None,
        store_id=str(raw["storeId"]) if raw.get("storeId") else None,
        subtotal=float(raw["subTotal"]) if raw.get("subTotal") else None,
        total=float(raw["cartTotalValue"]) if raw.get("cartTotalValue") else None,
        quantity_of_items=raw.get("quantityOfItems"),
        items=items,
    )


# ---------------------------------------------------------------------------
# Celeiro helpers
# ---------------------------------------------------------------------------

_CELEIRO_SEARCH_URL = (
    "https://services.vipcommerce.com.br/api-admin/v1/org/25/filial/1"
    "/centro_distribuicao/1/loja/buscas/produtos/termo/{termo}"
)
_CELEIRO_OFFERS_URL = (
    "https://services.vipcommerce.com.br/api-admin/v1/org/25/filial/1"
    "/centro_distribuicao/1/loja/produtos/em-oferta"
)


def _celeiro_parse_product(item: dict[str, Any]) -> CeleiroProduct:
    oferta = (
        cast("dict[str, Any]", item["oferta"]) if item["oferta"] is not None else None
    )
    if oferta is None:
        preco = float(item["preco"])
        preco_antigo = None
    else:
        preco = float(oferta["preco_oferta"])
        preco_antigo = float(oferta["preco_antigo"])
    return CeleiroProduct(
        id=int(item["produto_id"]),
        partial_link=str(item["link"]),
        nome=str(item["descricao"]),
        em_oferta=bool(item["em_oferta"]),
        preco=preco,
        preco_antigo=preco_antigo,
        unidade=cast("UnitTypes", str(item["unidade_sigla"])),
    )


def _celeiro_fuzzy_filter(
    products: list[CeleiroProduct],
    keywords: list[str],
    threshold: int = 80,
) -> list[CeleiroProduct]:
    return [
        p
        for p in products
        if all(
            fuzz.partial_ratio(kw.lower(), p.nome.lower()) > threshold
            for kw in keywords
        )
    ]


async def _celeiro_headers() -> dict[str, str]:
    cookies = await get_cookies()
    return {
        "OrganizationId": "25",
        "DomainKey": "celeiro.com.br",
        "Authorization": cookies["vip-token"],
        "sessao-id": cookies["sessao-id"],
    }


# ---------------------------------------------------------------------------
# Tool: search_products
# ---------------------------------------------------------------------------


class CeleiroSearchParams(BaseModel):
    min: float | None = Field(None, description="Minimum price filter")
    max: float | None = Field(None, description="Maximum price filter")
    em_oferta: bool | None = Field(None, description="On sale only")
    departamento: int | None = Field(None, description="Department ID")
    secao: int | None = Field(None, description="Section ID")
    orderby: CeleiroOrderBy | None = Field(None, description="Sort order")
    only_available: bool = Field(True, description="Hide out-of-stock products")


@mcp.tool()
async def search_products(
    supermarket: Supermarket,
    query: str,
    # --- Brasão params ---
    brasao_store_id: str = "1",
    brasao_page: int = 1,
    brasao_page_size: int = 20,
    brasao_sort_by: BrasaoSortBy = "RELEVANCE",
    brasao_department_id: str | None = None,
    brasao_min_price: float | None = None,
    brasao_max_price: float | None = None,
    # --- Celeiro params ---
    celeiro_params: CeleiroSearchParams | None = None,
) -> list[BrasaoProduct] | list[CeleiroProduct]:
    """Searches for products at a supermarket by keyword.

    Supported supermarkets: "brasao", "celeiro"

    Args:
        supermarket: Which supermarket to search — "brasao" or "celeiro".
        query: Search term (e.g. "cafe", "arroz integral").

        Brasão-specific args (ignored for celeiro):
            brasao_store_id: Store ID (default "1" = Brasão Avenida).
            brasao_page: Page number (default 1).
            brasao_page_size: Results per page, max 50 (default 20).
            brasao_sort_by: RELEVANCE | PRICE_ASC | PRICE_DESC | NAME_ASC | NAME_DESC.
            brasao_department_id: Restrict to a department.
            brasao_min_price / brasao_max_price: Price range filter.

        Celeiro-specific args (ignored for brasao):
            celeiro_params: CeleiroSearchParams with min/max price, em_oferta,
                            departamento, secao, orderby, only_available.
    """
    if supermarket == "brasao":
        price_filter = None
        if brasao_min_price is not None or brasao_max_price is not None:
            price_filter = {
                "minimumPrice": brasao_min_price,
                "maximumPrice": brasao_max_price,
            }

        gql = """
        query SearchProducts(
          $storeId: String! $page: Int! $pageSize: Int!
          $search: String $sortBy: ProductSortByType
          $departmentId: String $price: ProductPriceRangeInput
        ) {
          ecommerceProducts(
            storeId: $storeId page: $page pageSize: $pageSize
            search: $search sortBy: $sortBy departmentId: $departmentId price: $price
          ) {
            records
            products {
              id modelId name slug image price priceWithDiscount discount
              brand department stock weighable
              unitOfMeasurement { name abbreviation }
            }
          }
        }
        """
        data = await _brasao_graphql(
            gql,
            {
                "storeId": brasao_store_id,
                "page": brasao_page,
                "pageSize": brasao_page_size,
                "search": query,
                "sortBy": brasao_sort_by,
                "departmentId": brasao_department_id,
                "price": price_filter,
            },
        )
        result = data.get("data", {}).get("ecommerceProducts", {})
        products = [_brasao_parse_product(p) for p in result.get("products", [])]
        logger.info(
            f"[brasao] search '{query}': {len(products)}/{result.get('records', 0)}"
        )
        return products

    if supermarket == "celeiro":
        cp = celeiro_params or CeleiroSearchParams()
        headers = await _celeiro_headers()
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                _CELEIRO_SEARCH_URL.format(termo=query),
                headers=headers,
                params={
                    "min": cp.min,
                    "max": cp.max,
                    "em_oferta": cp.em_oferta,
                    "departamento": cp.departamento,
                    "secao": cp.secao,
                    "orderby": cp.orderby,
                },
            )
        body = resp.json()
        if "data" not in body or "produtos" not in body["data"]:
            logger.error(f"[celeiro] unexpected response for search '{query}'")
            return []
        items = [
            _celeiro_parse_product(item)
            for item in body["data"]["produtos"]
            if not cp.only_available or item.get("disponivel")
        ]
        filtered = _celeiro_fuzzy_filter(items, query.split())
        logger.info(f"[celeiro] search '{query}': {len(filtered)} results")
        return filtered

    _not_supported(supermarket, "search_products")


# ---------------------------------------------------------------------------
# Tool: get_offers
# ---------------------------------------------------------------------------


@mcp.tool()
async def get_offers(
    supermarket: Supermarket,
    product_name: str = "",
    only_available: bool = True,
) -> list[CeleiroProduct]:
    """Fetches all products currently on offer, paginating through every page.

    Supported supermarkets: "celeiro"

    Args:
        supermarket: Which supermarket to query. Currently only "celeiro" is supported.
        product_name: Optional keyword filter (case-insensitive). Leave empty for all offers.
        only_available: Hide out-of-stock products (default True).
    """
    if supermarket == "celeiro":
        headers = await _celeiro_headers()
        all_products: list[CeleiroProduct] = []
        page = 1
        while True:
            async with httpx.AsyncClient() as client:
                resp = await client.get(
                    _CELEIRO_OFFERS_URL, headers=headers, params={"page": page}
                )
            body = resp.json()
            if not body.get("success") or "data" not in body:
                logger.error(f"[celeiro] get_offers page {page}: unexpected response")
                break
            total_pages = body.get("paginator", {}).get("total_pages", 1)
            rebuilt = [
                _celeiro_parse_product(item)
                for item in body["data"]
                if not only_available or item.get("disponivel")
            ]
            all_products.extend(rebuilt)
            logger.info(f"[celeiro] get_offers: page {page}/{total_pages}")
            if page >= total_pages:
                break
            page += 1
        keyword = product_name.strip().lower()
        if keyword:
            all_products = [p for p in all_products if keyword in p.nome.lower()]
        logger.info(f"[celeiro] get_offers: returning {len(all_products)} offers")
        return all_products

    _not_supported(supermarket, "get_offers")


# ---------------------------------------------------------------------------
# Tool: calculate_ratio  (supermarket-agnostic utility)
# ---------------------------------------------------------------------------


class Razao(BaseModel):
    quantidade: float = Field(..., description="Quantity of the product")
    preco: float = Field(..., description="Price of the product")
    unidade: UnitTypes = Field(..., description="Unit of measurement")
    preco_por_unidade: float = Field(..., description="Price per unit of measurement")


@mcp.tool()
async def calculate_ratio(quantidade: float, preco: float, unidade: UnitTypes) -> Razao:
    """Calculates the unit price ratio to allow fair price comparison across different pack sizes.

    Args:
        quantidade: Quantity of the product.
        preco: Price of the product.
        unidade: Unit of measurement (G, KG, ML, LT, UN).
    """
    return Razao(
        quantidade=quantidade,
        preco=preco,
        unidade=unidade,
        preco_por_unidade=round(preco / quantidade, 4),
    )


# ---------------------------------------------------------------------------
# Tool: list_stores
# ---------------------------------------------------------------------------


@mcp.tool()
async def list_stores(supermarket: Supermarket) -> list[dict]:
    """Lists all available stores for a supermarket.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket to query. Currently only "brasao" is supported.
    """
    if supermarket == "brasao":
        gql = """
        query {
          stores(showOnHomepage: true) {
            id name slug hasDelivery hasPickUp
            address {
              street number neighborhood
              city { name state { federativeUnit } }
            }
          }
        }
        """
        data = await _brasao_graphql(gql)
        stores = data.get("data", {}).get("stores", [])
        logger.info(f"[brasao] list_stores: {len(stores)} stores")
        return stores

    _not_supported(supermarket, "list_stores")


# ---------------------------------------------------------------------------
# Tool: list_departments
# ---------------------------------------------------------------------------


@mcp.tool()
async def list_departments(supermarket: Supermarket, store_id: str = "1") -> list[dict]:
    """Lists all product departments for a store.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket to query. Currently only "brasao" is supported.
        store_id: Store ID (Brasão default: "1" = Avenida).
    """
    if supermarket == "brasao":
        gql = """
        query GetDepartments($id: String!) {
          store(id: $id) {
            departments { id name slug children { id name slug } }
          }
        }
        """
        data = await _brasao_graphql(gql, {"id": store_id})
        departments = data.get("data", {}).get("store", {}).get("departments", [])
        logger.info(f"[brasao] list_departments(store={store_id}): {len(departments)}")
        return departments

    _not_supported(supermarket, "list_departments")


# ---------------------------------------------------------------------------
# Tool: login
# ---------------------------------------------------------------------------


@mcp.tool()
async def login(supermarket: Supermarket, username: str, password: str) -> dict:
    """Authenticates a user and returns a JWT access token for cart operations.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket to authenticate against.
        username: CPF or email.
        password: User password.

    Returns:
        Dict with 'access_token' and basic consumer info.
    """
    if supermarket == "brasao":
        mutation = """
        mutation Login($username: String!, $password: String!) {
          login(username: $username, password: $password) {
            accessToken
            consumer { id name email }
          }
        }
        """
        data = await _brasao_graphql(
            mutation, {"username": username, "password": password}
        )
        errors = data.get("errors")
        if errors:
            raise ValueError(
                f"Login failed: {errors[0].get('message', 'Unknown error')}"
            )
        result = data.get("data", {}).get("login", {})
        return {
            "access_token": result.get("accessToken"),
            "consumer": result.get("consumer", {}),
        }

    _not_supported(supermarket, "login")


# ---------------------------------------------------------------------------
# Tool: get_cart
# ---------------------------------------------------------------------------


@mcp.tool()
async def get_cart(supermarket: Supermarket, store_id: str, token: str) -> Cart:
    """Retrieves the current shopping cart for the authenticated user.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket's cart to retrieve.
        store_id: Store ID the cart belongs to.
        token: JWT access token from login().
    """
    if supermarket == "brasao":
        return await _brasao_get_cart(store_id, token)

    _not_supported(supermarket, "get_cart")


# ---------------------------------------------------------------------------
# Tool: add_to_cart
# ---------------------------------------------------------------------------


@mcp.tool()
async def add_to_cart(
    supermarket: Supermarket,
    product_id: str,
    quantity: int,
    store_id: str,
    token: str,
) -> Cart:
    """Adds a product to the cart (or updates its quantity if already present).

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket's cart to update.
        product_id: Product ID from search_products().
        quantity: Desired quantity. Use 0 to remove the item.
        store_id: Store ID the product belongs to.
        token: JWT access token from login().
    """
    if supermarket == "brasao":
        mutation = """
        mutation AddOrUpdateCartItem($data: AddOrUpdateCartItemInput!) {
          addOrUpdateCartItem(data: $data) {
            cartItem {
              id quantity price discount remarks
              product {
                id modelId name slug image price priceWithDiscount discount
                brand department stock weighable
                unitOfMeasurement { name abbreviation }
              }
            }
          }
        }
        """
        data = await _brasao_graphql(
            mutation,
            {
                "data": {
                    "productId": product_id,
                    "quantity": quantity,
                    "storeId": store_id,
                }
            },
            token=token,
        )
        errors = data.get("errors")
        if errors:
            raise ValueError(
                f"GraphQL error: {errors[0].get('message', 'Unknown error')}"
            )
        logger.info(f"[brasao] add_to_cart: product {product_id} x{quantity}")
        return await _brasao_get_cart(store_id, token)

    _not_supported(supermarket, "add_to_cart")


# ---------------------------------------------------------------------------
# Tool: set_item_remark
# ---------------------------------------------------------------------------


@mcp.tool()
async def set_item_remark(
    supermarket: Supermarket,
    item_id: str,
    remarks: str,
    store_id: str,
    token: str,
) -> dict:
    """Sets or updates the observation/note for a specific cart item.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket's cart item to annotate.
        item_id: Cart item ID (from get_cart items, NOT the product ID).
        remarks: Note to attach (e.g. "sem pele", "bem passado").
        store_id: Store ID the cart belongs to.
        token: JWT access token from login().
    """
    if supermarket == "brasao":
        mutation = """
        mutation SetCartItemRemarks($data: SetCartItemRemarksInput!) {
          setCartItemRemarks(data: $data) { message __typename }
        }
        """
        data = await _brasao_graphql(
            mutation,
            {"data": {"itemId": item_id, "remarks": remarks, "storeId": store_id}},
            token=token,
        )
        errors = data.get("errors")
        if errors:
            raise ValueError(
                f"GraphQL error: {errors[0].get('message', 'Unknown error')}"
            )
        result = data.get("data", {}).get("setCartItemRemarks", {})
        logger.info(f"[brasao] set_item_remark: item {item_id}")
        return {
            "message": result.get("message"),
            "item_id": item_id,
            "remarks": remarks,
        }

    _not_supported(supermarket, "set_item_remark")


# ---------------------------------------------------------------------------


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
