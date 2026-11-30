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
from src.models.produto import Razao, UnitTypes
from src.repositories import brasao
from src.repositories.brasao import SortBy
from src.tools.base import Supermarket, not_supported
from src.tools.session import brasao_session, brasao_store_id, receipt_document_no

# Nome próprio no rancho: é o que aparece em `$defs` no schema da tool
type BrasaoSortBy = SortBy


async def search_products(
    supermarket: Supermarket,
    query: str,
    # --- Brasão params ---
    brasao_page: int = 1,
    brasao_page_size: int = 20,
    brasao_sort_by: BrasaoSortBy = "RELEVANCE",
    brasao_department_id: str | None = None,
    brasao_min_price: float | None = None,
    brasao_max_price: float | None = None,
) -> list[BrasaoProduct]:
    """Searches for products at a supermarket by keyword.

    Supported supermarkets: "brasao"

    Results keep only products whose name matches each word of 3+ letters in the term (accents,
    plurals, small typos and size units are tolerated). Filtering is per page, so a page may
    have fewer items than requested. If nothing on the page matches, the unfiltered API results
    are returned and may include unrelated items. The brasao_min_price / brasao_max_price range
    is also applied per page, with no unfiltered fallback: a page may be empty even when later
    pages have products in range, so check more pages before concluding there is none. To find
    the cheapest option, search with RELEVANCE and compare the prices, or check each product's
    name and department before choosing: sorting by price can put a similar product that is not
    the one requested at the top. LOWER_PRICE sorts by the full `price` and ignores promotions
    and wholesale, so it does not give the cheapest product. Use `effective_price` (the
    promotional price when there is one), not `price`, as the item price when calculating and
    comparing the price per kg/L; when the desired quantity reaches the `min_quantity` of a
    `wholesale` entry, use that wholesale `price` (per item) instead. For weighable products
    these prices are per kg.

    Args:
        supermarket: Which supermarket to search — currently only "brasao".
        query: Search term (e.g. "cafe", "arroz integral").

        Brasão-specific args:
            brasao_page: Page number (default 1).
            brasao_page_size: Results per page, max 50 (default 20).
            brasao_sort_by: RELEVANCE | LOWER_PRICE | HIGHER_PRICE |
                ALPHABETICAL_ASC | ALPHABETICAL_DESC.
            brasao_department_id: Restrict to a department.
            brasao_min_price / brasao_max_price: Optional effective_price range (inclusive).
    """
    if supermarket == "brasao":
        return await brasao.search_products(
            search=query,
            store_id=brasao_store_id(),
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


# Desativada: a loja é fixa por BRASAO_STORE_ID (hoje só a Avenida entrega), então o modelo não
# precisa listar as lojas. `brasao.list_stores` segue em uso por `_store_slug`.
# async def list_stores(supermarket: Supermarket) -> list[dict]:
#     """Lists all available stores for a supermarket.
#
#     Supported supermarkets: "brasao"
#
#     Args:
#         supermarket: Which supermarket to query. Currently only "brasao" is supported.
#     """
#     if supermarket == "brasao":
#         return await brasao.list_stores()
#
#     not_supported(supermarket, "list_stores")


async def list_departments(supermarket: Supermarket) -> list[dict]:
    """Lists all product departments of the store.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket to query. Currently only "brasao" is supported.
    """
    if supermarket == "brasao":
        return await brasao.list_departments(brasao_store_id())

    not_supported(supermarket, "list_departments")


async def get_cart(supermarket: Supermarket, ctx: Context) -> Cart:
    """Retrieves the current shopping cart of the logged-in account.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket's cart to retrieve.
    """
    if supermarket == "brasao":
        return await brasao_session(ctx).call(
            lambda token: brasao.get_cart(brasao_store_id(), token)
        )

    not_supported(supermarket, "get_cart")


async def add_to_cart(
    supermarket: Supermarket,
    product_id: str,
    quantity: float,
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
    """
    if supermarket == "brasao":

        async def operation(token: str) -> Cart:
            await brasao.add_or_update_cart_item(
                product_id, quantity, brasao_store_id(), token
            )
            return await brasao.get_cart(brasao_store_id(), token)

        return await brasao_session(ctx).call(operation)

    not_supported(supermarket, "add_to_cart")


async def set_item_remark(
    supermarket: Supermarket,
    item_id: str,
    remarks: str,
    ctx: Context,
) -> dict:
    """Sets or updates the observation/note for a specific cart item.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket's cart item to annotate.
        item_id: Cart item ID (from get_cart items, NOT the product ID).
        remarks: Note to attach (e.g. "sem pele", "bem passado").
    """
    if supermarket == "brasao":
        result = await brasao_session(ctx).call(
            lambda token: brasao.set_cart_item_remarks(
                item_id, remarks, brasao_store_id(), token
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
    page: int = 1,
    page_size: int = 50,
) -> ShoppingListPage:
    """Retrieves the items of a shopping list, with the product as sold in the store.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket the list belongs to.
        shopping_list_id: List ID from list_shopping_lists().
        page: Page number, starting at 1. Defaults to 1.
        page_size: Items per page. Defaults to 50.

    Returns:
        Total item count (records) and the items of the page, each with model_id, checked and
        product (null when the product is not available in the store).
    """
    if supermarket == "brasao":
        return await brasao_session(ctx).call(
            lambda token: brasao.get_shopping_list(
                shopping_list_id, token, brasao_store_id(), page, page_size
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


async def list_addresses(supermarket: Supermarket, ctx: Context) -> list[Address]:
    """Lists the delivery addresses of the logged-in account.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket's account to read.

    Returns:
        Addresses with id, street, number, complement, neighborhood, city, state, postal code
        and main (true for the main address). Coordinates are not returned.
    """
    if supermarket == "brasao":
        return await brasao_session(ctx).call(brasao.list_addresses)

    not_supported(supermarket, "list_addresses")


async def get_delivery_options(
    supermarket: Supermarket,
    ctx: Context,
    address_id: str | None = None,
) -> DeliveryOptions:
    """Lists how the order can be received: delivery or pick-up, with dates and time windows.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket to query.
        address_id: Address for delivery (from list_addresses()). Defaults to the main address.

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
    if supermarket == "brasao":
        return await brasao_session(ctx).call(
            lambda token: brasao.get_delivery_options(
                brasao_store_id(), address_id, token
            )
        )

    not_supported(supermarket, "get_delivery_options")


async def set_delivery(
    supermarket: Supermarket,
    delivery_type: Literal["delivery", "pickup"],
    ctx: Context,
    time_range_id: str | None = None,
    address_id: str | None = None,
    delivery_option_id: str | None = None,
    receiver_name: str | None = None,
) -> dict:
    """Sets in the real cart how the order is received (delivery or pick-up) and the time window.

    Supported supermarkets: "brasao"

    Alters the real cart: confirm the choice with the user before calling. For delivery, the
    window is checked against get_delivery_options() before anything is saved. For pick-up
    with a time_range_id, the pick-up type is saved first and the window is checked after
    (the pick-up schedule is only readable then), so an invalid window can leave the cart set
    to pick-up. The window the cart stores can differ from the label of the schedule (check
    start and end with get_checkout_summary()).

    Args:
        supermarket: Which supermarket's cart to update.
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

    Returns:
        Dict with the API message and what was saved (for pick-up without time_range_id, also
        pickup_dates and a note).
    """
    if supermarket == "brasao":
        return await brasao_session(ctx).call(
            lambda token: brasao.set_delivery(
                delivery_type,
                time_range_id,
                address_id,
                delivery_option_id,
                receiver_name,
                brasao_store_id(),
                token,
            )
        )

    not_supported(supermarket, "set_delivery")


async def list_payment_methods(
    supermarket: Supermarket, ctx: Context
) -> PaymentMethods:
    """Lists the payment methods of the store.

    Supported supermarkets: "brasao"

    Args:
        supermarket: Which supermarket to query.

    Returns:
        offline methods (paid on delivery or pick-up: id, name, accepts_change), the online
        ones (not supported by set_payment) and the number of saved cards (their data is not
        returned). With an empty cart, the API returned no offline methods: add items first.
    """
    if supermarket == "brasao":
        return await brasao_session(ctx).call(
            lambda token: brasao.list_payment_methods(brasao_store_id(), token)
        )

    not_supported(supermarket, "list_payment_methods")


async def set_payment(
    supermarket: Supermarket,
    payment_method_id: str,
    ctx: Context,
    change_for: float = 0,
) -> dict:
    """Sets in the real cart a payment made on delivery or pick-up (offline).

    Supported supermarkets: "brasao"

    Alters the real cart: confirm the choice with the user before calling. Online payment is
    not supported.

    Args:
        supermarket: Which supermarket's cart to update.
        payment_method_id: Offline method id from list_payment_methods().
        change_for: Cash value to bring change for; 0 for none. Only for methods with
            accepts_change.

    Returns:
        Dict with the API message and the method saved.
    """
    if supermarket == "brasao":
        return await brasao_session(ctx).call(
            lambda token: brasao.set_offline_payment(
                payment_method_id, change_for, brasao_store_id(), token
            )
        )

    not_supported(supermarket, "set_payment")


async def set_order_remarks(
    supermarket: Supermarket, remarks: str, ctx: Context
) -> dict:
    """Sets the remark for the whole order, read by the store (not the per-item remark).

    Supported supermarkets: "brasao"

    Alters the real cart: confirm the remark with the user before calling. For one item use
    set_item_remark().

    Args:
        supermarket: Which supermarket's cart to update.
        remarks: Text for the store (e.g. "ring the bell twice").

    Returns:
        Dict with the API message and the remarks.
    """
    if supermarket == "brasao":
        return await brasao_session(ctx).call(
            lambda token: brasao.set_cart_remarks(remarks, brasao_store_id(), token)
        )

    not_supported(supermarket, "set_order_remarks")


async def get_checkout_summary(
    supermarket: Supermarket, ctx: Context
) -> CheckoutSummary:
    """Summarizes the cart for checkout: what create_order would send.

    Supported supermarkets: "brasao"

    Show it to the user and ask for confirmation before create_order().

    Args:
        supermarket: Which supermarket's cart to summarize.

    Returns:
        delivery_type, address, scheduled date and window (scheduled_start/end, as saved in the
        cart, which can differ from the schedule label), receiver, payment method and
        change_for, remarks, quantity_of_items, subtotal, shipping_cost and total_with_shipping.
    """
    if supermarket == "brasao":
        return await brasao_session(ctx).call(
            lambda token: brasao.get_checkout_summary(brasao_store_id(), token)
        )

    not_supported(supermarket, "get_checkout_summary")


async def create_order(
    supermarket: Supermarket,
    expected_total: float,
    ctx: Context,
    include_cpf_on_receipt: bool = False,
) -> OrderCreated:
    """PLACES THE REAL ORDER with the store. IRREVERSIBLE: the API cannot cancel it.

    Supported supermarkets: "brasao"

    Call only after get_checkout_summary() was shown to the user and they explicitly
    confirmed the order and its total; never to test. It makes one single request and never
    retries; if the answer is lost, check list_orders() before trying again. It refuses an
    empty cart, a cart without delivery type, time window or pay-on-delivery payment, and a
    total different from expected_total.

    Args:
        supermarket: Which supermarket to order from.
        expected_total: The total_with_shipping the user confirmed (tolerance of 1 cent).
        include_cpf_on_receipt: True to print the CPF of the account on the receipt.

    Returns:
        order_id and the API message.
    """
    if supermarket == "brasao":
        document = receipt_document_no() if include_cpf_on_receipt else None
        return await brasao_session(ctx).call(
            lambda token: brasao.create_order(
                expected_total, document, brasao_store_id(), token
            )
        )

    not_supported(supermarket, "create_order")
