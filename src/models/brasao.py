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
    link: str | None = Field(default=None, description="Full URL to the product page")

    def model_post_init(self, context: object, /) -> None:
        if self.link is None and self.slug:
            self.link = f"https://www.brasao.com.br/produto/{self.slug}"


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
