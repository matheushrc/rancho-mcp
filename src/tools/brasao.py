"""Tools do servidor `brasao`: só o Brasão, sem o parâmetro `supermarket`."""

from src.models.brasao import BrasaoProduct, Cart
from src.repositories import brasao as repo
from src.repositories.brasao import SortBy


async def list_stores() -> list[dict]:
    """Lists all available Brasão Supermercados stores with their IDs, names, and slugs.

    Returns:
        List of stores with id, name, slug, and location info.
    """
    return await repo.list_stores()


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

    Results keep only products whose name matches each word of 3+ letters in the term
    (accents, plurals, small typos and size units are tolerated). Filtering is per page, so a
    page may have fewer items than requested. If nothing on the page matches, the unfiltered
    API results are returned and may include unrelated items. To find the cheapest option,
    search with RELEVANCE and compare the prices, or check each product's name and department
    before choosing: sorting by price can put a similar product that is not the one requested
    at the top.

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
    return await repo.search_products(
        search=search,
        store_id=store_id,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        department_id=department_id,
        min_price=min_price,
        max_price=max_price,
    )


async def list_departments(store_id: str = "1") -> list[dict]:
    """Lists all product departments for a given Brasão store.

    Args:
        store_id: Store ID. Defaults to "1" (Brasão Avenida).

    Returns:
        List of departments with id, name, slug, and children sub-departments.
    """
    return await repo.list_departments(store_id)


async def get_cart(store_id: str, token: str) -> Cart:
    """Retrieves the current shopping cart for the authenticated user.

    Args:
        store_id: Store ID the cart belongs to.
        token: JWT access token obtained from login.

    Returns:
        Cart object with items, subtotal, and total.
    """
    return await repo.get_cart(store_id, token)


async def add_to_cart(
    product_id: str,
    quantity: float,
    store_id: str,
    token: str,
) -> Cart:
    """Adds a product to the shopping cart (or updates its quantity if already present).

    Args:
        product_id: ID of the product to add. Obtain from search_products().
        quantity: Final quantity of the product in the cart; it replaces the current
            quantity instead of adding to it. Use 0 to remove the item. For products
            sold by weight (unit kg) it is in kg and may be fractional (e.g. 0.3); for
            products sold by unit use a whole number, since the API rounds fractions.
        store_id: Store ID the product belongs to.
        token: JWT access token obtained from login.

    Returns:
        Updated Cart object reflecting the change.
    """
    await repo.add_or_update_cart_item(product_id, quantity, store_id, token)
    # Return the updated cart so the user sees the full picture
    return await repo.get_cart(store_id, token)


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
    result = await repo.set_cart_item_remarks(item_id, remarks, store_id, token)
    return {"message": result.get("message"), "item_id": item_id, "remarks": remarks}


async def login(username: str, password: str) -> dict:
    """Authenticates a user and returns the JWT access token needed for cart operations.

    Args:
        username: User's CPF (e.g. "00000000000").
        password: User's password.

    Returns:
        Dict with 'access_token' and basic consumer info (id, name, email).
    """
    result = await repo.login(username, password)
    return {
        "access_token": result.get("accessToken"),
        "consumer": result.get("consumer", {}),
    }
