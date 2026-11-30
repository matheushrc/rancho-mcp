"""
Tools do servidor `rancho`: cada uma roteia pelo parâmetro `supermarket`.

Supported supermarkets: "brasao"

Adding a new supermarket
------------------------
1. Add its name to the `Supermarket` type alias in `src/tools/base.py`.
2. Add its query documents in `src/queries/<supermarket>.py` and its API access in
   `src/repositories/<supermarket>.py`.
3. Add a case in each tool below that the supermarket supports; the others fall through to
   `not_supported`.
"""

from src.models.brasao import BrasaoProduct, Cart
from src.models.produto import Razao, UnitTypes
from src.repositories import brasao
from src.repositories.brasao import SortBy
from src.tools.base import Supermarket, not_supported

# Nome próprio no rancho: é o que aparece em `$defs` no schema da tool
type BrasaoSortBy = SortBy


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
) -> list[BrasaoProduct]:
    """Searches for products at a supermarket by keyword.

    Supported supermarkets: "brasao"

    Results keep only products whose name matches each word of 3+ letters in the term
    (accents, plurals, small typos and size units are tolerated). Filtering is per page, so a
    page may have fewer items than requested. If nothing on the page matches, the unfiltered
    API results are returned and may include unrelated items. To find the cheapest option,
    search with RELEVANCE and compare the prices, or check each product's name and department
    before choosing: sorting by price can put a similar product that is not the one requested
    at the top.

    Args:
        supermarket: Which supermarket to search — currently only "brasao".
        query: Search term (e.g. "cafe", "arroz integral").

        Brasão-specific args:
            brasao_store_id: Store ID (default "1" = Brasão Avenida).
            brasao_page: Page number (default 1).
            brasao_page_size: Results per page, max 50 (default 20).
            brasao_sort_by: RELEVANCE | LOWER_PRICE | HIGHER_PRICE |
                ALPHABETICAL_ASC | ALPHABETICAL_DESC.
            brasao_department_id: Restrict to a department.
            brasao_min_price / brasao_max_price: Price range filter.
    """
    if supermarket == "brasao":
        return await brasao.search_products(
            search=query,
            store_id=brasao_store_id,
            page=brasao_page,
            page_size=brasao_page_size,
            sort_by=brasao_sort_by,
            department_id=brasao_department_id,
            min_price=brasao_min_price,
            max_price=brasao_max_price,
        )

    not_supported(supermarket, "search_products")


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


async def list_stores(supermarket: Supermarket) -> list[dict]:
    """Lists all available stores for a supermarket.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket to query. Currently only "brasao" is supported.
    """
    if supermarket == "brasao":
        return await brasao.list_stores()

    not_supported(supermarket, "list_stores")


async def list_departments(supermarket: Supermarket, store_id: str = "1") -> list[dict]:
    """Lists all product departments for a store.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket to query. Currently only "brasao" is supported.
        store_id: Store ID (Brasão default: "1" = Avenida).
    """
    if supermarket == "brasao":
        return await brasao.list_departments(store_id)

    not_supported(supermarket, "list_departments")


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
        result = await brasao.login(username, password)
        return {
            "access_token": result.get("accessToken"),
            "consumer": result.get("consumer", {}),
        }

    not_supported(supermarket, "login")


async def get_cart(supermarket: Supermarket, store_id: str, token: str) -> Cart:
    """Retrieves the current shopping cart for the authenticated user.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket's cart to retrieve.
        store_id: Store ID the cart belongs to.
        token: JWT access token from login().
    """
    if supermarket == "brasao":
        return await brasao.get_cart(store_id, token)

    not_supported(supermarket, "get_cart")


async def add_to_cart(
    supermarket: Supermarket,
    product_id: str,
    quantity: float,
    store_id: str,
    token: str,
) -> Cart:
    """Adds a product to the cart (or updates its quantity if already present).

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket's cart to update.
        product_id: Product ID from search_products().
        quantity: Final quantity in the cart; it replaces the current quantity instead of
            adding to it. Use 0 to remove the item. For products sold by weight (unit kg)
            it is in kg and may be fractional (e.g. 0.3); for products sold by unit use a
            whole number, since the API rounds fractions.
        store_id: Store ID the product belongs to.
        token: JWT access token from login().
    """
    if supermarket == "brasao":
        await brasao.add_or_update_cart_item(product_id, quantity, store_id, token)
        return await brasao.get_cart(store_id, token)

    not_supported(supermarket, "add_to_cart")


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
        result = await brasao.set_cart_item_remarks(item_id, remarks, store_id, token)
        return {
            "message": result.get("message"),
            "item_id": item_id,
            "remarks": remarks,
        }

    not_supported(supermarket, "set_item_remark")
