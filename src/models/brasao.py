from pydantic import BaseModel, Field


class BrasaoStore(BaseModel):
    id: str = Field(..., description="Store ID")
    name: str = Field(..., description="Store name")
    slug: str = Field(..., description="Store slug")


class BrasaoProduct(BaseModel):
    id: str = Field(..., description="Product ID")
    model_id: str | None = Field(None, description="Model ID")
    name: str = Field(..., description="Product name")
    slug: str = Field(..., description="Product slug")
    image: str | None = Field(None, description="Product image URL")
    price: float = Field(..., description="Product price")
    price_with_discount: float | None = Field(None, description="Price with discount")
    discount: float | None = Field(None, description="Discount percentage")
    brand: str | None = Field(None, description="Product brand")
    department: str | None = Field(None, description="Product department")
    stock: float | None = Field(None, description="Stock quantity")
    weighable: bool | None = Field(
        None, description="Whether the product is sold by weight"
    )
    unit_of_measurement: str | None = Field(
        None, description="Unit of measurement abbreviation"
    )
    link: str | None = Field(
        default=None,
        description="Full URL to the product page on the store's site; null when unavailable",
    )


class CartItem(BaseModel):
    id: str = Field(..., description="Cart item ID")
    product_id: str = Field(..., description="Product ID")
    name: str = Field(..., description="Product name")
    quantity: float = Field(
        ..., description="Quantity in cart (kg for weighed products)"
    )
    price: float = Field(..., description="Unit price")
    discount: float | None = Field(None, description="Item discount")


class Cart(BaseModel):
    consumer_id: str | None = Field(None, description="Consumer ID")
    store_id: str | None = Field(None, description="Store ID")
    subtotal: float | None = Field(None, description="Cart subtotal")
    total: float | None = Field(None, description="Cart total")
    quantity_of_items: int | None = Field(None, description="Total number of items")
    items: list[CartItem] = Field(default_factory=list, description="Cart items")


class OrderSummary(BaseModel):
    id: str = Field(
        ..., description="Order ID; pass it to get_order for the full item list"
    )
    status: str = Field(..., description="Order status (e.g. DELIVERED, CANCELED)")
    created_date: str | None = Field(
        None, description="When the order was placed (ISO 8601)"
    )
    scheduled_date: str | None = Field(
        None, description="Delivery or pick-up date (ISO 8601)"
    )
    delivery_type: str | None = Field(None, description="DELIVERY or PICK_UP")
    store_name: str | None = Field(None, description="Store the order was placed in")
    quantity_items: float | None = Field(
        None, description="Sum of the item quantities, not the number of distinct items"
    )
    total: float | None = Field(None, description="Order total")


class OrderPage(BaseModel):
    page: int = Field(..., description="Current page")
    pages: int = Field(..., description="Total number of pages")
    orders: list[OrderSummary] = Field(
        default_factory=list, description="Orders, newest first"
    )


class OrderItem(BaseModel):
    name: str = Field(..., description="Product name at the time of the order")
    quantity: float = Field(..., description="Quantity (kg for weighed products)")
    price: float | None = Field(None, description="Unit price at the time of the order")
    product_id: str | None = Field(
        None, description="Product ID (not the modelId used by shopping lists)"
    )


class OrderDetail(OrderSummary):
    shipping_cost: float | None = Field(None, description="Shipping cost")
    scheduled_start: str | None = Field(None, description="Start of the time window")
    scheduled_end: str | None = Field(None, description="End of the time window")
    remarks: str | None = Field(None, description="Order remarks")
    items: list[OrderItem] = Field(
        default_factory=list, description="All items of the order"
    )


class ShoppingList(BaseModel):
    id: str = Field(..., description="Shopping list ID")
    name: str = Field(..., description="Shopping list name")
    item_count: int | None = Field(None, description="Number of items in the list")


class ShoppingListItem(BaseModel):
    model_id: str = Field(..., description="Model ID, the key of list items")
    checked: bool = Field(..., description="Whether the item is checked off")
    product: BrasaoProduct | None = Field(
        None, description="Product in the requested store; null when unavailable there"
    )


class ShoppingListPage(BaseModel):
    records: int = Field(..., description="Total number of items in the list")
    items: list[ShoppingListItem] = Field(
        default_factory=list, description="Items of this page"
    )


class Address(BaseModel):
    id: str = Field(..., description="Address ID; pass it as address_id")
    street: str | None = Field(None, description="Street")
    number: str | None = Field(None, description="Street number")
    complement: str | None = Field(None, description="Complement")
    neighborhood: str | None = Field(None, description="Neighborhood")
    city: str | None = Field(None, description="City (not set in the checkout summary)")
    state: str | None = Field(None, description="State abbreviation")
    postal_code: str | None = Field(None, description="Postal code (CEP)")
    main: bool | None = Field(
        None, description="Whether it is the main address of the account"
    )


class TimeRange(BaseModel):
    id: str = Field(..., description="Time range ID; pass it as time_range_id")
    from_time: str = Field(..., description="Start of the window (HH:MM)")
    to_time: str = Field(..., description="End of the window (HH:MM)")
    price: float | None = Field(None, description="Extra price of this window")
    disabled: bool = Field(..., description="True when the window cannot be chosen")


class ScheduleDay(BaseModel):
    date: str = Field(..., description="Date (YYYY-MM-DD)")
    time_ranges: list[TimeRange] = Field(
        default_factory=list, description="Windows of the day"
    )


class DeliveryType(BaseModel):
    type: str = Field(..., description="DELIVERY or PICK_UP")
    minimum_order: float | None = Field(None, description="Minimum order value")
    delivers_address: bool | None = Field(
        None, description="Whether the store delivers to the address (delivery only)"
    )


class DeliveryOption(BaseModel):
    id: str = Field(..., description="Pass it as delivery_option_id")
    name: str = Field(..., description="Delivery kind (e.g. Normal)")
    shipping_price: float | None = Field(None, description="Shipping cost")
    minimum_order: float | None = Field(None, description="Minimum order value")
    warning: str | None = Field(None, description="Notice from the store")
    dates: list[ScheduleDay] = Field(
        default_factory=list, description="Dates with their time windows"
    )


class DeliveryOptions(BaseModel):
    address_id: str | None = Field(None, description="Address the delivery data is for")
    types: list[DeliveryType] = Field(
        default_factory=list, description="Delivery types the store offers"
    )
    delivery_options: list[DeliveryOption] = Field(
        default_factory=list,
        description="Delivery kinds with freight and windows; empty without delivery",
    )
    pickup_dates: list[ScheduleDay] = Field(
        default_factory=list,
        description="Pick-up dates and windows; empty without pick-up",
    )
    pickup_note: str | None = Field(
        None, description="Why the pick-up windows could not be read, when that happens"
    )


class PaymentMethod(BaseModel):
    id: str = Field(..., description="Pass it as payment_method_id")
    name: str = Field(..., description="Method name")
    accepts_change: bool | None = Field(
        None, description="Whether change_for is accepted (offline methods only)"
    )


class PaymentMethods(BaseModel):
    offline: list[PaymentMethod] = Field(
        default_factory=list,
        description="Pay on delivery or pick-up; the only ones set_payment accepts",
    )
    online: list[PaymentMethod] = Field(
        default_factory=list, description="Online methods; not supported by set_payment"
    )
    saved_cards_count: int = Field(
        0, description="Number of cards saved in the account"
    )


class CheckoutSummary(BaseModel):
    delivery_type: str | None = Field(None, description="DELIVERY or PICK_UP")
    address: Address | None = Field(None, description="Delivery address")
    scheduled_date: str | None = Field(None, description="Scheduled date (ISO 8601)")
    scheduled_start: str | None = Field(
        None, description="Start of the window saved in the cart"
    )
    scheduled_end: str | None = Field(
        None, description="End of the window saved in the cart"
    )
    delivery_time_range_id: str | None = Field(
        None, description="Chosen delivery window"
    )
    pickup_time_range_id: str | None = Field(None, description="Chosen pick-up window")
    receiver_name: str | None = Field(None, description="Who receives the order")
    payment_type: str | None = Field(None, description="e.g. UPON_DELIVERY")
    payment_method: str | None = Field(None, description="Chosen payment method name")
    change_for: float | None = Field(None, description="Cash to bring change for")
    remarks: str | None = Field(None, description="Remarks of the whole order")
    quantity_of_items: float | None = Field(None, description="Quantity of items")
    subtotal: float | None = Field(None, description="Items subtotal")
    shipping_cost: float | None = Field(None, description="Shipping cost")
    total_with_shipping: float | None = Field(
        None, description="Total to pay; pass it as expected_total to create_order"
    )


class OrderCreated(BaseModel):
    order_id: str = Field(..., description="ID of the order that was placed")
    message: str | None = Field(None, description="Message from the API")
