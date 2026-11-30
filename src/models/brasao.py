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
