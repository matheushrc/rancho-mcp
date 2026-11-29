from typing import Literal

from pydantic import BaseModel, Field

type UnitTypes = Literal["G", "KG", "ML", "LT", "UN"]


class Produto(BaseModel):
    nome: str = Field(..., description="Product name")
    marca: str | None = Field(None, description="Product brand")
    preco: float = Field(..., description="Product price")
    quantidade: float | None = Field(None, description="Product quantity")
    unidade: UnitTypes = Field(..., description="Unit of measurement")
    razao: float = Field(1.0, description="Price ratio for unit conversion")
