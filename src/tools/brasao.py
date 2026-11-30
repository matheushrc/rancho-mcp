"""Tools do servidor `brasao`: só o Brasão, sem o parâmetro `supermarket`.

As tools autenticadas recebem `ctx: Context` (fora do schema) e usam a conta do `.env` pela
`BrasaoSession` de `src/tools/session.py`; nenhuma recebe token.
"""

from typing import Literal

from mcp.server.mcpserver import Context

from src.models.brasao import (
    Address,
    BrasaoProduct,
    Cart,
    CheckoutSummary,
    DeliveryOptions,
    OrderCreated,
    OrderDetail,
    OrderPage,
    PaymentMethods,
    ShoppingList,
    ShoppingListPage,
)
from src.repositories import brasao as repo
from src.repositories.brasao import SortBy
from src.tools.session import brasao_session, receipt_document_no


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


async def list_addresses(ctx: Context) -> list[Address]:
    """Lists the delivery addresses of the logged-in account.

    Returns:
        Addresses with id, street, number, complement, neighborhood, city, state, postal code
        and main (true for the main address). Coordinates are not returned.
    """
    return await brasao_session(ctx).call(repo.list_addresses)


async def get_delivery_options(
    ctx: Context, address_id: str | None = None, store_id: str = "1"
) -> DeliveryOptions:
    """Lists how the order can be received: delivery or pick-up, with dates and time windows.

    Args:
        address_id: Address for delivery (from list_addresses()). Defaults to the main address.
        store_id: Store ID. Defaults to "1" (Brasão Avenida).

    Returns:
        types (minimum order of each), delivery_options (id, name, shipping_price,
        minimum_order, warning and dates with time_ranges: id, from_time, to_time, price,
        disabled) and pickup_dates. Windows with disabled=true cannot be chosen. The id of a
        delivery option goes in set_delivery's delivery_option_id and the id of a window in
        time_range_id. With an empty cart, delivery_options came back empty from the API: add
        items first. pickup_note carries the API refusal when pick-up windows cannot be read: the
        API reads them only after the pick-up type is saved, so call set_delivery(
        delivery_type="pickup") without time_range_id to save it and get the windows.
    """

    async def operation(token: str) -> DeliveryOptions:
        return await repo.get_delivery_options(store_id, address_id, token)

    return await brasao_session(ctx).call(operation)


async def set_delivery(
    delivery_type: Literal["delivery", "pickup"],
    ctx: Context,
    time_range_id: str | None = None,
    address_id: str | None = None,
    delivery_option_id: str | None = None,
    receiver_name: str | None = None,
    store_id: str = "1",
) -> dict:
    """Sets in the real cart how the order is received (delivery or pick-up) and the time window.

    Alters the real cart: confirm the choice with the user before calling. For delivery, the
    window is checked against get_delivery_options() before anything is saved. For pick-up
    with a time_range_id, the pick-up type is saved first and the window is checked after
    (the pick-up schedule is only readable then), so an invalid window can leave the cart set
    to pick-up. The window the cart stores can differ from the label of the schedule (check
    start and end with get_checkout_summary()).

    Args:
        delivery_type: "delivery" or "pickup".
        time_range_id: Window id, not disabled. Required for delivery (from
            get_delivery_options() delivery_options[].dates). For pick-up, leave it out first:
            the pick-up type is saved alone and the pick-up windows are returned
            (pickup_dates); then call again with the chosen time_range_id.
        address_id: Delivery address (from list_addresses()). Defaults to the main address.
            Optional for pick-up.
        delivery_option_id: Delivery kind id (delivery_options[].id, e.g. Normal). Needed for
            delivery unless the address has a single option.
        receiver_name: Who receives the order. Defaults to the name of the account.
        store_id: Store ID. Defaults to "1" (Brasão Avenida).

    Returns:
        Dict with the API message and what was saved (for pick-up without time_range_id, also
        pickup_dates and a note).
    """
    return await brasao_session(ctx).call(
        lambda token: repo.set_delivery(
            delivery_type,
            time_range_id,
            address_id,
            delivery_option_id,
            receiver_name,
            store_id,
            token,
        )
    )


async def list_payment_methods(ctx: Context, store_id: str = "1") -> PaymentMethods:
    """Lists the payment methods of a store.

    Args:
        store_id: Store ID. Defaults to "1" (Brasão Avenida).

    Returns:
        offline methods (paid on delivery or pick-up: id, name, accepts_change), the online
        ones (not supported by set_payment) and the number of saved cards (their data is not
        returned). With an empty cart, the API returned no offline methods: add items first.
    """
    return await brasao_session(ctx).call(
        lambda token: repo.list_payment_methods(store_id, token)
    )


async def set_payment(
    payment_method_id: str, ctx: Context, change_for: float = 0, store_id: str = "1"
) -> dict:
    """Sets in the real cart a payment made on delivery or pick-up (offline).

    Alters the real cart: confirm the choice with the user before calling. Online payment is
    not supported.

    Args:
        payment_method_id: Offline method id from list_payment_methods().
        change_for: Cash value to bring change for; 0 for none. Only for methods with
            accepts_change.
        store_id: Store ID. Defaults to "1" (Brasão Avenida).

    Returns:
        Dict with the API message and the method saved.
    """
    return await brasao_session(ctx).call(
        lambda token: repo.set_offline_payment(
            payment_method_id, change_for, store_id, token
        )
    )


async def set_order_remarks(remarks: str, ctx: Context, store_id: str = "1") -> dict:
    """Sets the remark for the whole order, read by the store (not the per-item remark).

    Alters the real cart: confirm the remark with the user before calling. For one item use
    set_item_remark().

    Args:
        remarks: Text for the store (e.g. "ring the bell twice").
        store_id: Store ID. Defaults to "1" (Brasão Avenida).

    Returns:
        Dict with the API message and the remarks.
    """
    return await brasao_session(ctx).call(
        lambda token: repo.set_cart_remarks(remarks, store_id, token)
    )


async def get_checkout_summary(ctx: Context, store_id: str = "1") -> CheckoutSummary:
    """Summarizes the cart for checkout: what create_order would send.

    Show it to the user and ask for confirmation before create_order().

    Args:
        store_id: Store ID. Defaults to "1" (Brasão Avenida).

    Returns:
        delivery_type, address, scheduled date and window (scheduled_start/end, as saved in the
        cart, which can differ from the schedule label), receiver, payment method and
        change_for, remarks, quantity_of_items, subtotal, shipping_cost and total_with_shipping.
    """
    return await brasao_session(ctx).call(
        lambda token: repo.get_checkout_summary(store_id, token)
    )


async def create_order(
    expected_total: float,
    ctx: Context,
    include_cpf_on_receipt: bool = False,
    store_id: str = "1",
) -> OrderCreated:
    """PLACES THE REAL ORDER with the store. IRREVERSIBLE: the API cannot cancel it.

    Call only after get_checkout_summary() was shown to the user and they explicitly
    confirmed the order and its total; never to test. It makes one single request and never
    retries; if the answer is lost, check list_orders() before trying again. It refuses an
    empty cart, a cart without delivery type, time window or pay-on-delivery payment, and a
    total different from expected_total.

    Args:
        expected_total: The total_with_shipping the user confirmed (tolerance of 1 cent).
        include_cpf_on_receipt: True to print the CPF of the account on the receipt.
        store_id: Store ID. Defaults to "1" (Brasão Avenida).

    Returns:
        order_id and the API message.
    """
    document = receipt_document_no() if include_cpf_on_receipt else None
    return await brasao_session(ctx).call(
        lambda token: repo.create_order(expected_total, document, store_id, token)
    )
