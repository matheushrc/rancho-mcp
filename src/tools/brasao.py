"""Tools do servidor `brasao`: só o Brasão, sem o parâmetro `supermarket`.

As tools autenticadas recebem `ctx: Context` (fora do schema) e usam a conta do `.env` pela
`BrasaoSession` de `src/tools/session.py`; nenhuma recebe token.
"""

from mcp.server.mcpserver import Context

from src.models.brasao import (
    BrasaoProduct,
    Cart,
    OrderDetail,
    OrderPage,
    ShoppingList,
    ShoppingListPage,
)
from src.repositories import brasao as repo
from src.repositories.brasao import SortBy
from src.tools.session import brasao_session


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


async def get_cart(store_id: str, ctx: Context) -> Cart:
    """Retrieves the current shopping cart of the logged-in account.

    Args:
        store_id: Store ID the cart belongs to.

    Returns:
        Cart object with items, subtotal, and total.
    """
    return await brasao_session(ctx).call(lambda token: repo.get_cart(store_id, token))


async def add_to_cart(
    product_id: str,
    quantity: float,
    store_id: str,
    ctx: Context,
) -> Cart:
    """Adds a product to the shopping cart (or updates its quantity if already present).

    Args:
        product_id: ID of the product to add. Obtain from search_products().
        quantity: Final quantity of the product in the cart; it replaces the current
            quantity instead of adding to it. Use 0 to remove the item. For products
            sold by weight (unit kg) it is in kg and may be fractional (e.g. 0.3); for
            products sold by unit use a whole number, since the API rounds fractions.
        store_id: Store ID the product belongs to.

    Returns:
        Updated Cart object reflecting the change.
    """

    async def operation(token: str) -> Cart:
        await repo.add_or_update_cart_item(product_id, quantity, store_id, token)
        # Return the updated cart so the user sees the full picture
        return await repo.get_cart(store_id, token)

    return await brasao_session(ctx).call(operation)


async def set_item_remark(
    item_id: str,
    remarks: str,
    store_id: str,
    ctx: Context,
) -> dict:
    """Sets or updates the remark/observation for a specific cart item.

    Args:
        item_id: The cart item ID (from get_cart, not the product ID).
        remarks: The note to attach to the item (e.g. "sem pele", "bem passado").
        store_id: Store ID the cart belongs to.

    Returns:
        Dict with a confirmation message.
    """
    result = await brasao_session(ctx).call(
        lambda token: repo.set_cart_item_remarks(item_id, remarks, store_id, token)
    )
    return {"message": result.get("message"), "item_id": item_id, "remarks": remarks}


async def list_orders(ctx: Context, page: int = 1, page_size: int = 10) -> OrderPage:
    """Lists the order history of the logged-in account, newest first, without the items.

    Orders include canceled ones (status CANCELED). Use get_order() for the items of one order.

    Args:
        page: Page number, starting at 1. Defaults to 1.
        page_size: Orders per page. Defaults to 10.

    Returns:
        Page with the orders (id, status, dates, store, total, quantity_items) and the total
        number of pages. quantity_items is the sum of the quantities, not the number of lines.
    """
    return await brasao_session(ctx).call(
        lambda token: repo.list_orders(token, page, page_size)
    )


async def get_order(order_id: str, ctx: Context) -> OrderDetail:
    """Retrieves one past order with all of its items.

    Args:
        order_id: Order ID from list_orders().

    Returns:
        Order with its items (name, quantity, price and product_id at the time of the order).
        Quantities are in kg for weighed products and may be fractional. product_id is not
        the model_id used by shopping lists; search_products() returns the model_id.
    """
    return await brasao_session(ctx).call(lambda token: repo.get_order(order_id, token))


async def list_shopping_lists(ctx: Context) -> list[ShoppingList]:
    """Lists the shopping lists of the logged-in account.

    Returns:
        Lists with id, name and item_count.
    """
    return await brasao_session(ctx).call(repo.list_shopping_lists)


async def get_shopping_list(
    shopping_list_id: str,
    ctx: Context,
    store_id: str = "1",
    page: int = 1,
    page_size: int = 50,
) -> ShoppingListPage:
    """Retrieves the items of a shopping list, with the product as sold in one store.

    Args:
        shopping_list_id: List ID from list_shopping_lists().
        store_id: Store whose price and stock are shown. Defaults to "1" (Brasão Avenida).
        page: Page number, starting at 1. Defaults to 1.
        page_size: Items per page. Defaults to 50.

    Returns:
        Total item count (records) and the items of the page, each with model_id, checked and
        product (null when the product is not available in that store).
    """
    return await brasao_session(ctx).call(
        lambda token: repo.get_shopping_list(
            shopping_list_id, token, store_id, page, page_size
        )
    )


async def create_shopping_list(name: str, ctx: Context) -> ShoppingList:
    """Creates an empty shopping list in the real account.

    Args:
        name: List name, with 3 or more characters.

    Returns:
        The created list with its id.
    """
    return await brasao_session(ctx).call(
        lambda token: repo.create_shopping_list(name, token)
    )


async def add_to_shopping_list(
    shopping_list_id: str, model_id: str, ctx: Context
) -> dict:
    """Adds a product to one shopping list of the real account (other lists are unchanged).

    Args:
        shopping_list_id: List ID from list_shopping_lists().
        model_id: The product's model_id (NOT its id), from search_products().

    Returns:
        Dict with the API result ("synced") and the ids sent.
    """
    result = await brasao_session(ctx).call(
        lambda token: repo.add_item_to_shopping_list(shopping_list_id, model_id, token)
    )
    return {
        "result": result,
        "shopping_list_id": shopping_list_id,
        "model_id": model_id,
    }


async def remove_from_shopping_list(
    shopping_list_id: str, model_id: str, ctx: Context
) -> dict:
    """Removes a product from a shopping list of the real account (only that item is removed).

    Args:
        shopping_list_id: List ID from list_shopping_lists().
        model_id: The item's model_id, as shown by get_shopping_list().

    Returns:
        Dict with the API result ("deleted") and the ids sent.
    """
    result = await brasao_session(ctx).call(
        lambda token: repo.remove_item_from_shopping_list(
            shopping_list_id, model_id, token
        )
    )
    return {
        "result": result,
        "shopping_list_id": shopping_list_id,
        "model_id": model_id,
    }
