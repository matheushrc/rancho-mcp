import sys
from pathlib import Path
from typing import Any, Literal, cast

import httpx
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.utilities.logging import configure_logging, get_logger
from pydantic import BaseModel, Field

# Updated: Fixed cookies.json path to use absolute path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.models import CeleiroProduct, UnitTypes
from src.utils import get_cookies

# Configure logging for MCPServer
configure_logging(level="INFO")
logger = get_logger(__name__)

mcp = MCPServer(name="celeiro")


SEARCH_ENDPOINT = "https://services.vipcommerce.com.br/api-admin/v1/org/25/filial/1/centro_distribuicao/1/loja/buscas/produtos/termo/{termo_de_busca}"

type OrderType = Literal[
    "produto.preco:asc",
    "produto.preco:desc",
    "produto.nome:asc",
    "produto.nome:desc",
]


class SearchParams(BaseModel):
    min: float | None = Field(description="Minimum price filter", default=0.0)
    max: float | None = Field(description="Maximum price filter", default=0.0)
    em_oferta: bool | None = Field(description="On sale filter", default=False)
    departamento: int | None = Field(description="Department ID filter", default=0)
    secao: int | None = Field(description="Section ID filter", default=0)
    orderby: OrderType | None = Field(
        description="Order by filter",
        default="produto.preco:asc",
    )
    only_available: bool = Field(
        description="Filter out unavailable (out of stock) products",
        default=True,
    )


def rebuild_product_data(item: dict[str, Any]) -> dict[str, Any]:
    """Prepare raw API data for CeleiroProduct model."""
    oferta = (
        cast("dict[str, Any]", item["oferta"]) if item["oferta"] is not None else None
    )

    # Extract price data
    if oferta is None:
        preco = float(item["preco"])
        preco_antigo = None
    else:
        preco = float(oferta["preco_oferta"])
        preco_antigo = float(oferta["preco_antigo"])

    return {
        "id": int(item["produto_id"]),
        "partial_link": str(item["link"]),
        "nome": str(item["descricao"]),
        "em_oferta": bool(item["em_oferta"]),
        "preco": preco,
        "preco_antigo": preco_antigo,
        "unidade": cast("UnitTypes", str(item["unidade_sigla"])),
    }


def fuzzwuzzy_filtering(
    products: list[CeleiroProduct],
    keywords: list[str],
    threshold: int = 80,
) -> list[CeleiroProduct]:
    from fuzzywuzzy import fuzz

    filtered = [
        product
        for product in products
        if all(
            fuzz.partial_ratio(keyword.lower(), product.nome.lower()) > threshold
            for keyword in keywords
        )
    ]
    return filtered


class Razao(BaseModel):
    quantidade: float = Field(..., description="Quantity of the product")
    preco: float = Field(..., description="Price of the product")
    unidade: UnitTypes = Field(..., description="Unit of measurement")
    preco_por_unidade: float = Field(
        ...,
        description="Price per unit of measurement",
    )


@mcp.tool()
async def calculate_ratio(
    quantidade: float,
    preco: float,
    unidade: UnitTypes,
) -> Razao:
    """Calculates the price ratio for unit conversion equalizing the units of measurement.

    Args:
        quantidade (float): Quantity of the product
        preco (float): Price of the product
        unidade (UnitTypes): Unit of measurement
    Returns:
        Razao: Price ratio for unit conversion

    """
    razao = preco / quantidade
    return Razao(
        quantidade=quantidade,
        preco=preco,
        unidade=unidade,
        preco_por_unidade=round(razao, 4),
    )


OFFERS_ENDPOINT = "https://services.vipcommerce.com.br/api-admin/v1/org/25/filial/1/centro_distribuicao/1/loja/produtos/em-oferta"


@mcp.tool()
async def get_offers(
    product_name: str = "",
    only_available: bool = True,
) -> list[CeleiroProduct]:
    """Fetches ALL products currently on offer from Celeiro, paginating through
    every page of the dedicated /produtos/em-oferta endpoint.

    Args:
        product_name (str): Optional keyword filter. When provided, only products
            whose name contains the keyword (case-insensitive) are returned.
            Leave empty to get all active offers.
        only_available (bool): Filter out unavailable (out of stock) products. Defaults to True.

    """
    cookies = await get_cookies()
    headers = {
        "OrganizationId": "25",
        "DomainKey": "celeiro.com.br",
        "Authorization": cookies["vip-token"],
        "sessao-id": cookies["sessao-id"],
    }

    all_products: list[CeleiroProduct] = []
    page = 1

    while True:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                OFFERS_ENDPOINT,
                headers=headers,
                params={"page": page},
            )
        body = response.json()

        if not body.get("success") or "data" not in body:
            logger.error(
                f"Unexpected API response on get_offers page {page}: "
                f"status={response.status_code} keys={list(body.keys())}",
            )
            break

        items = body["data"]
        paginator = body.get("paginator", {})
        total_pages = paginator.get("total_pages", 1)

        rebuilt = [
            CeleiroProduct(**rebuild_product_data(item))
            for item in items
            if not only_available or item.get("disponivel")
        ]
        all_products.extend(rebuilt)

        logger.info(
            f"get_offers: page {page}/{total_pages} — {len(items)} products fetched",
        )

        if page >= total_pages:
            break
        page += 1

    # Optional keyword filter
    keyword = product_name.strip().lower()
    if keyword:
        all_products = [p for p in all_products if keyword in p.nome.lower()]

    logger.info(f"get_offers: returning {len(all_products)} total offers")
    return all_products


@mcp.tool()
async def search_product(
    product_name: str,
    search_params: SearchParams | None = None,
):
    """Searches for products on the Celeiro website using the provided product name and optional search parameters.

    Args:
        product_name (str): Name of the product to search for, will also be used as keywords for filtering
        search_params (Optional[SearchParams], optional): Search parameters to filter the product search. Defaults to None.

    Returns:
        List[CeleiroProduct]: A list of products matching the search criteria.

    """
    keywords = product_name.split(" ")
    cookies = await get_cookies()
    async with httpx.AsyncClient() as client:
        produtos = await client.get(
            SEARCH_ENDPOINT.format(termo_de_busca=product_name),
            headers={
                "OrganizationId": "25",
                "DomainKey": "celeiro.com.br",
                "Authorization": cookies["vip-token"],
                "sessao-id": cookies["sessao-id"],
            },
            params={
                "min": search_params.min if search_params else None,
                "max": search_params.max if search_params else None,
                "em_oferta": search_params.em_oferta if search_params else None,
                "departamento": search_params.departamento if search_params else None,
                "secao": search_params.secao if search_params else None,
                "orderby": search_params.orderby if search_params else None,
            },
        )

    body = produtos.json()
    if "data" not in body or "produtos" not in body["data"]:
        logger.error(
            f"Unexpected API response for search_product('{product_name}'): "
            f"status={produtos.status_code} keys={list(body.keys())}",
        )
        return []

    only_available = search_params.only_available if search_params else True
    rebuilt_products: list[CeleiroProduct] = [
        CeleiroProduct(**rebuild_product_data(item))
        for item in body["data"]["produtos"]
        if not only_available or item.get("disponivel")
    ]

    filtered_products = fuzzwuzzy_filtering(rebuilt_products, keywords)

    return filtered_products


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
