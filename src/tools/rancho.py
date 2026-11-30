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
4. The authenticated tools take `ctx: Context` (outside the schema) and read the logged-in
   session from the server `lifespan` (`src/tools/session.py`, today only the Brasão account);
   a supermarket with login needs its own session there.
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
from src.models.produto import Razao, UnitTypes
from src.repositories import brasao
from src.repositories.brasao import SortBy
from src.tools.base import Supermarket, not_supported
from src.tools.session import brasao_session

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


async def get_cart(supermarket: Supermarket, store_id: str, ctx: Context) -> Cart:
    """Retrieves the current shopping cart of the logged-in account.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket's cart to retrieve.
        store_id: Store ID the cart belongs to.
    """
    if supermarket == "brasao":
        return await brasao_session(ctx).call(
            lambda token: brasao.get_cart(store_id, token)
        )

    not_supported(supermarket, "get_cart")


async def add_to_cart(
    supermarket: Supermarket,
    product_id: str,
    quantity: float,
    store_id: str,
    ctx: Context,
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
    """
    if supermarket == "brasao":

        async def operation(token: str) -> Cart:
            await brasao.add_or_update_cart_item(product_id, quantity, store_id, token)
            return await brasao.get_cart(store_id, token)

        return await brasao_session(ctx).call(operation)

    not_supported(supermarket, "add_to_cart")


async def set_item_remark(
    supermarket: Supermarket,
    item_id: str,
    remarks: str,
    store_id: str,
    ctx: Context,
) -> dict:
    """Sets or updates the observation/note for a specific cart item.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket's cart item to annotate.
        item_id: Cart item ID (from get_cart items, NOT the product ID).
        remarks: Note to attach (e.g. "sem pele", "bem passado").
        store_id: Store ID the cart belongs to.
    """
    if supermarket == "brasao":
        result = await brasao_session(ctx).call(
            lambda token: brasao.set_cart_item_remarks(
                item_id, remarks, store_id, token
            )
        )
        return {
            "message": result.get("message"),
            "item_id": item_id,
            "remarks": remarks,
        }

    not_supported(supermarket, "set_item_remark")


async def list_orders(
    supermarket: Supermarket, ctx: Context, page: int = 1, page_size: int = 10
) -> OrderPage:
    """Lists the order history of the logged-in account, newest first, without the items.

    Supported supermarkets: "brasao"

    Orders include canceled ones (status CANCELED). Use get_order() for the items of one order.

    Args:
        supermarket: Which supermarket's orders to list.
        page: Page number, starting at 1. Defaults to 1.
        page_size: Orders per page. Defaults to 10.

    Returns:
        Page with the orders (id, status, dates, store, total, quantity_items) and the total
        number of pages. quantity_items is the sum of the quantities, not the number of lines.
    """
    if supermarket == "brasao":
        return await brasao_session(ctx).call(
            lambda token: brasao.list_orders(token, page, page_size)
        )

    not_supported(supermarket, "list_orders")


async def get_order(
    supermarket: Supermarket, order_id: str, ctx: Context
) -> OrderDetail:
    """Retrieves one past order with all of its items.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket the order belongs to.
        order_id: Order ID from list_orders().

    Returns:
        Order with its items (name, quantity, price and product_id at the time of the order).
        Quantities are in kg for weighed products and may be fractional. product_id is not
        the model_id used by shopping lists; search_products() returns the model_id.
    """
    if supermarket == "brasao":
        return await brasao_session(ctx).call(
            lambda token: brasao.get_order(order_id, token)
        )

    not_supported(supermarket, "get_order")


async def list_shopping_lists(
    supermarket: Supermarket, ctx: Context
) -> list[ShoppingList]:
    """Lists the shopping lists of the logged-in account.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket's lists to list.

    Returns:
        Lists with id, name and item_count.
    """
    if supermarket == "brasao":
        return await brasao_session(ctx).call(brasao.list_shopping_lists)

    not_supported(supermarket, "list_shopping_lists")


async def get_shopping_list(
    supermarket: Supermarket,
    shopping_list_id: str,
    ctx: Context,
    store_id: str = "1",
    page: int = 1,
    page_size: int = 50,
) -> ShoppingListPage:
    """Retrieves the items of a shopping list, with the product as sold in one store.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket the list belongs to.
        shopping_list_id: List ID from list_shopping_lists().
        store_id: Store whose price and stock are shown (Brasão default: "1" = Avenida).
        page: Page number, starting at 1. Defaults to 1.
        page_size: Items per page. Defaults to 50.

    Returns:
        Total item count (records) and the items of the page, each with model_id, checked and
        product (null when the product is not available in that store).
    """
    if supermarket == "brasao":
        return await brasao_session(ctx).call(
            lambda token: brasao.get_shopping_list(
                shopping_list_id, token, store_id, page, page_size
            )
        )

    not_supported(supermarket, "get_shopping_list")


async def create_shopping_list(
    supermarket: Supermarket, name: str, ctx: Context
) -> ShoppingList:
    """Creates an empty shopping list in the real account.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket to create the list in.
        name: List name, with 3 or more characters.

    Returns:
        The created list with its id.
    """
    if supermarket == "brasao":
        return await brasao_session(ctx).call(
            lambda token: brasao.create_shopping_list(name, token)
        )

    not_supported(supermarket, "create_shopping_list")


async def add_to_shopping_list(
    supermarket: Supermarket, shopping_list_id: str, model_id: str, ctx: Context
) -> dict:
    """Adds a product to one shopping list of the real account (other lists are unchanged).

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket the list belongs to.
        shopping_list_id: List ID from list_shopping_lists().
        model_id: The product's model_id (NOT its id), from search_products().

    Returns:
        Dict with the API result ("synced") and the ids sent.
    """
    if supermarket == "brasao":
        result = await brasao_session(ctx).call(
            lambda token: brasao.add_item_to_shopping_list(
                shopping_list_id, model_id, token
            )
        )
        return {
            "result": result,
            "shopping_list_id": shopping_list_id,
            "model_id": model_id,
        }

    not_supported(supermarket, "add_to_shopping_list")


async def remove_from_shopping_list(
    supermarket: Supermarket, shopping_list_id: str, model_id: str, ctx: Context
) -> dict:
    """Removes a product from a shopping list of the real account (only that item is removed).

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket the list belongs to.
        shopping_list_id: List ID from list_shopping_lists().
        model_id: The item's model_id, as shown by get_shopping_list().

    Returns:
        Dict with the API result ("deleted") and the ids sent.
    """
    if supermarket == "brasao":
        result = await brasao_session(ctx).call(
            lambda token: brasao.remove_item_from_shopping_list(
                shopping_list_id, model_id, token
            )
        )
        return {
            "result": result,
            "shopping_list_id": shopping_list_id,
            "model_id": model_id,
        }

    not_supported(supermarket, "remove_from_shopping_list")
