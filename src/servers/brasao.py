import sys
from pathlib import Path
from typing import Literal

import httpx
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.utilities.logging import configure_logging, get_logger

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.models.brasao import BrasaoProduct, Cart, CartItem

configure_logging(level="INFO")
logger = get_logger(__name__)

mcp = MCPServer(name="brasao")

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


@mcp.tool()
async def list_stores() -> list[dict]:
    """Lists all available Brasão Supermercados stores with their IDs, names, and slugs.

    Returns:
        List of stores with id, name, slug, and location info.
    """
    query = """
    query {
      stores(showOnHomepage: true) {
        id
        name
        slug
        hasDelivery
        hasPickUp
        address {
          street
          number
          neighborhood
          city {
            name
            state { federativeUnit }
          }
        }
      }
    }
    """
    data = await _graphql(query)
    stores = data.get("data", {}).get("stores", [])
    logger.info(f"list_stores: found {len(stores)} stores")
    return stores


@mcp.tool()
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
    """Searches for products on Brasão Supermercados by keyword.

    Args:
        search: Search term (e.g. "cafe", "arroz integral").
        store_id: Store ID to search in. Defaults to "1" (Brasão Avenida).
                  Use list_stores() to find other store IDs.
        page: Page number for pagination. Defaults to 1.
        page_size: Number of results per page (max 50). Defaults to 20.
        sort_by: Sort order — RELEVANCE, LOWER_PRICE, HIGHER_PRICE,
            ALPHABETICAL_ASC, ALPHABETICAL_DESC.
        department_id: Optional department ID to restrict the search.
        min_price: Optional minimum price filter.
        max_price: Optional maximum price filter.

    Returns:
        List of matching BrasaoProduct objects.
    """
    price_filter = None
    if min_price is not None or max_price is not None:
        price_filter = {
            "minimumPrice": min_price,
            "maximumPrice": max_price,
        }

    query = """
    query SearchProducts(
      $storeId: String!
      $page: Int!
      $pageSize: Int!
      $search: String
      $sortBy: ProductSortByType
      $departmentId: String
      $price: ProductPriceRangeInput
    ) {
      ecommerceProducts(
        storeId: $storeId
        page: $page
        pageSize: $pageSize
        search: $search
        sortBy: $sortBy
        departmentId: $departmentId
        price: $price
      ) {
        page
        records
        products {
          id
          modelId
          name
          slug
          image
          price
          priceWithDiscount
          discount
          brand
          department
          stock
          weighable
          unitOfMeasurement { name abbreviation }
        }
      }
    }
    """
    variables = {
        "storeId": store_id,
        "page": page,
        "pageSize": page_size,
        "search": search,
        "sortBy": sort_by,
        "departmentId": department_id,
        "price": price_filter,
    }

    data = await _graphql(query, variables)
    result = data.get("data", {}).get("ecommerceProducts", {})
    products_raw = result.get("products", [])
    records = result.get("records", 0)

    products = [_parse_product(p) for p in products_raw]
    logger.info(
        f"search_products('{search}'): {len(products)}/{records} returned (page {page})"
    )
    return products


@mcp.tool()
async def list_departments(store_id: str = "1") -> list[dict]:
    """Lists all product departments for a given Brasão store.

    Args:
        store_id: Store ID. Defaults to "1" (Brasão Avenida).

    Returns:
        List of departments with id, name, slug, and children sub-departments.
    """
    query = """
    query GetDepartments($id: String!) {
      store(id: $id) {
        departments {
          id
          name
          slug
          children { id name slug }
        }
      }
    }
    """
    data = await _graphql(query, {"id": store_id})
    departments = data.get("data", {}).get("store", {}).get("departments", [])
    logger.info(f"list_departments(store={store_id}): {len(departments)} departments")
    return departments


@mcp.tool()
async def get_cart(store_id: str, token: str) -> Cart:
    """Retrieves the current shopping cart for the authenticated user.

    Args:
        store_id: Store ID the cart belongs to.
        token: JWT access token obtained from login.

    Returns:
        Cart object with items, subtotal, and total.
    """
    query = """
    query Cart($storeId: ID!) {
      cart(storeId: $storeId) {
        consumerId
        storeId
        subTotal
        cartTotalValue
        quantityOfItems
        cartItems {
          id
          quantity
          price
          discount
          product { id name }
        }
      }
    }
    """
    data = await _graphql(query, {"storeId": store_id}, token=token)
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


@mcp.tool()
async def add_to_cart(
    product_id: str,
    quantity: int,
    store_id: str,
    token: str,
) -> Cart:
    """Adds a product to the shopping cart (or updates its quantity if already present).

    Args:
        product_id: ID of the product to add. Obtain from search_products().
        quantity: Quantity to add. Use 0 to remove the item.
        store_id: Store ID the product belongs to.
        token: JWT access token obtained from login.

    Returns:
        Updated Cart object reflecting the change.
    """
    mutation = """
    mutation AddOrUpdateCartItem($data: AddOrUpdateCartItemInput!) {
      addOrUpdateCartItem(data: $data) {
        cartItem {
          id
          quantity
          price
          discount
          remarks
          product {
            id
            modelId
            name
            slug
            image
            price
            priceWithDiscount
            discount
            brand
            department
            stock
            weighable
            unitOfMeasurement { name abbreviation }
          }
        }
      }
    }
    """
    variables = {
        "data": {
            "productId": product_id,
            "quantity": quantity,
            "storeId": store_id,
        }
    }

    data = await _graphql(mutation, variables, token=token)
    errors = data.get("errors")
    if errors:
        logger.error(f"add_to_cart error: {errors}")
        raise ValueError(f"GraphQL error: {errors[0].get('message', 'Unknown error')}")

    logger.info(
        f"add_to_cart: product {product_id} x{quantity} added to store {store_id} cart"
    )

    # Return the updated cart so the user sees the full picture
    return await get_cart(store_id=store_id, token=token)


@mcp.tool()
async def set_item_remark(
    item_id: str,
    remarks: str,
    store_id: str,
    token: str,
) -> dict:
    """Sets or updates the remark/observation for a specific cart item.

    Args:
        item_id: The cart item ID (from get_cart, not the product ID).
        remarks: The note to attach to the item (e.g. "sem pele", "bem passado").
        store_id: Store ID the cart belongs to.
        token: JWT access token obtained from login.

    Returns:
        Dict with a confirmation message.
    """
    mutation = """
    mutation SetCartItemRemarks($data: SetCartItemRemarksInput!) {
      setCartItemRemarks(data: $data) {
        message
        __typename
      }
    }
    """
    variables = {
        "data": {
            "itemId": item_id,
            "remarks": remarks,
            "storeId": store_id,
        }
    }
    data = await _graphql(mutation, variables, token=token)
    errors = data.get("errors")
    if errors:
        logger.error(f"set_item_remark error: {errors}")
        raise ValueError(f"GraphQL error: {errors[0].get('message', 'Unknown error')}")

    result = data.get("data", {}).get("setCartItemRemarks", {})
    logger.info(f"set_item_remark: item {item_id} remark set")
    return {"message": result.get("message"), "item_id": item_id, "remarks": remarks}


@mcp.tool()
async def login(username: str, password: str) -> dict:
    """Authenticates a user and returns the JWT access token needed for cart operations.

    Args:
        username: User's CPF (e.g. "00000000000").
        password: User's password.

    Returns:
        Dict with 'access_token' and basic consumer info (id, name, email).
    """
    mutation = """
    mutation Login($username: String!, $password: String!) {
      login(username: $username, password: $password) {
        accessToken
        consumer {
          id
          name
          email
        }
      }
    }
    """
    data = await _graphql(mutation, {"username": username, "password": password})
    errors = data.get("errors")
    if errors:
        raise ValueError(f"Login failed: {errors[0].get('message', 'Unknown error')}")

    result = data.get("data", {}).get("login", {})
    return {
        "access_token": result.get("accessToken"),
        "consumer": result.get("consumer", {}),
    }


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
