from typing import Self

from pydantic import Field, model_validator

from src.models.produto import Produto


class CeleiroProduct(Produto):
    produto_id: int = Field(alias="id", description="Product ID in Celeiro system")
    partial_link: str = Field(
        description="Partial link to the product page on Celeiro website",
    )
    link: str | None = Field(
        None,
        description="Full link to the product page on Celeiro website",
    )
    em_oferta: bool = Field(description="Indicates if the product is on sale")
    preco_antigo: float | None = Field(
        None,
        description="Old price before the discount, if applicable",
    )
    desconto: float | None = Field(
        None,
        description="Discount percentage if the product is on sale",
    )

    @model_validator(mode="after")
    def calculate_discount(self) -> Self:
        """Calculates the discount percentage based on the old and current prices.
        Returns None if the product is not on sale or if the old price is not available.
        """
        # updates desconto field
        if self.em_oferta and self.preco_antigo:
            discount = ((self.preco_antigo - self.preco) / self.preco_antigo) * 100
            self.desconto = round(discount, 2)
        return self

    @model_validator(mode="after")
    def generate_full_link(self) -> Self:
        """Generates the full URL to the product page on the Celeiro website."""
        self.link = (
            f"https://www.celeiro.com.br/produto/{self.produto_id}/{self.partial_link}"
        )
        return self
