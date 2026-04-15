# VIPCommerce API - Celeiro Endpoints Documentation

## Official Documentation

- **Postman Collection**: https://documenter.getpostman.com/view/4073770/api-vipcommerce/RVu2mqJo
- **Discovery date**: 2026-03-14 (via Playwright browser network monitoring on celeiro.com.br)

---

## 🏷️ Dedicated Offers Endpoint ✅ **CONFIRMED (Playwright)**

This is the **correct** endpoint to list ALL products currently on sale. Discovered by monitoring network requests on `celeiro.com.br/ofertas`.

```curl
GET /api-admin/v1/org/{org_id}/filial/{filial_id}/centro_distribuicao/{centro_id}/loja/produtos/em-oferta?page={page}
```

**Example:**

```curl
GET https://services.vipcommerce.com.br/api-admin/v1/org/25/filial/1/centro_distribuicao/1/loja/produtos/em-oferta?page=1
```

### Response Structure

```json
{
  "success": true,
  "data": [
    {
      "produto_id": 56,
      "descricao": "Produto Em Oferta Exemplo",
      "preco": "22.99",
      "em_oferta": true,
      "oferta": {
        "preco_antigo": "24.99",
        "preco_oferta": "22.99"
      },
      "link": "produto-em-oferta-exemplo",
      "unidade_sigla": "UN"
    }
  ],
  "paginator": {
    "page": 1,
    "items_per_page": 40,
    "total_pages": 15,
    "total_items": 580
  }
}
```

> **Key differences from the search endpoint:**
>
> - `data` is a **direct list** (not `data.produtos`)
> - Includes a `paginator` object with `total_pages` and `total_items`
> - No search term required — returns ALL active offers
> - Also has a filters companion: `GET .../loja/produtos/em-oferta/filtros`

### Pagination

Iterate from `page=1` to `paginator.total_pages` to fetch all offers:

```python
page = 1
while page <= total_pages:
    response = GET .../em-oferta?page={page}
    page += 1
```

---

## 🔍 Search Products Endpoint

> **Note:** Use the [`em_oferta` filter](#5-em_oferta---offers-only-filter-confirmed) to filter offers **within a search**.
> To list ALL offers without a specific search term, use the [dedicated endpoint above](#-dedicated-offers-endpoint-confirmed-playwright).

### Endpoint

```pwsh
GET /api-admin/v1/org/{org_id}/filial/{filial_id}/centro_distribuicao/{centro_id}/loja/buscas/produtos/termo/{search_term}
```

## 🎯 DISCOVERED WORKING FILTERS (via Playwright Browser Analysis)

Analysis performed on: 2025-02-03 using Playwright MCP to monitor network requests while interacting with celeiro.com.br website.

**✅ Total: 6 Working Filters Confirmed**

---

### 1. `page` - Pagination ✅ **CONFIRMED**

- **Purpose**: Navigate through paginated results
- **Type**: Integer
- **Example**: `page=2`
- **Default**: `page=1`
- **Behavior**: Each page returns ~40 items

```
GET .../termo/tomate?page=2
```

---

### 2. `orderby` - Sorting ✅ **CONFIRMED**

- **Purpose**: Sort search results by different criteria
- **Type**: String (field:direction format)
- **Discovered via**: Clicking "Ordenar por" dropdown → "Menor Preço"

**Available Values**:

| Value                | Description                       |
| -------------------- | --------------------------------- |
| `produto.preco:asc`  | Menor Preço (lowest price first)  |
| `produto.preco:desc` | Maior Preço (highest price first) |
| `produto.nome:asc`   | A - Z (alphabetical)              |
| `produto.nome:desc`  | Z - A (reverse alphabetical)      |
| (default)            | Padrão (relevance)                |

```
GET .../termo/tomate?orderby=produto.preco:asc
```

---

### 3. `departamento` - Department Filter ✅ **CONFIRMED**

- **Purpose**: Filter products by department (broad category)
- **Type**: Integer (department ID)
- **Discovered via**: Clicking "MERCEARIA" filter button

**Known Department IDs**:

| ID  | Department           |
| --- | -------------------- |
| 1   | BAZAR                |
| 2   | PET SHOP             |
| 3   | BEBIDAS              |
| 4   | MERCEARIA            |
| 5   | AÇOUGUE              |
| 6   | CONGELADOS           |
| 7   | PEIXES               |
| 8   | HORTIFRUTI           |
| 9   | LIMPEZA              |
| 10  | VIVER BEM            |
| 11  | PADARIA              |
| 12  | PERFUMARIA E HIGIENE |
| 13  | LÁCTEOS E FRIOS      |
| 220 | PASCOA               |
| 221 | NATAL                |
| 245 | VINHOS E DESTILADOS  |

```pwsh
GET .../termo/tomate?departamento=4
```

---

### 4. `secao` - Section/Category Filter ✅ **CONFIRMED**

- **Purpose**: Filter products by section/category (specific category within department)
- **Type**: Integer (section ID)
- **Discovered via**: Clicking "MOLHOS" filter button

**Known Section IDs**:

| ID  | Section                | Parent Dept |
| --- | ---------------------- | ----------- |
| 163 | MOLHOS                 | MERCEARIA   |
| 154 | CONSERVAS SALGADAS     | MERCEARIA   |
| 174 | FRUTAS                 | HORTIFRUTI  |
| 188 | LEGUMES                | HORTIFRUTI  |
| 210 | PEIXES ENLATADOS       | PEIXES      |
| 152 | JARDINAGEM             | BAZAR       |
| 223 | QUEIJOS                | LÁCTEOS     |
| 177 | BISCOITO INTEGRAL      | MERCEARIA   |
| 20  | SALGADINHOS E PETISCOS | MERCEARIA   |

```
GET .../termo/tomate?secao=163
GET .../termo/tomate?departamento=4&secao=163  # Combined
```

---

### 5. `em_oferta` - Offers Only Filter ✅ **CONFIRMED**

- **Purpose**: Show only products that are on sale/promotion
- **Type**: Boolean string
- **Discovered via**: Clicking the "Exibir apenas produtos em Oferta" toggle switch

**Values**:

| Value  | Description                |
| ------ | -------------------------- |
| `true` | Only show products on sale |
| (omit) | Show all products          |

```
GET .../termo/tomate?em_oferta=true
```

---

### 6. `session` - Session Tracking ✅ **OBSERVED**

- **Purpose**: Track search session for analytics
- **Type**: UUID string
- **Note**: Optional, used by the website for analytics

```
GET .../termo/tomate?session=31f96e9a-d92d-42ce-9951-5f0adbdfe219
```

---

## Combined Filter Examples

```bash
# Products with "tomate", MERCEARIA department, MOLHOS section, sorted by price
GET .../termo/tomate?departamento=4&secao=163&orderby=produto.preco:asc

# Products on sale only, page 2
GET .../termo/extrato?em_oferta=true&page=2

# All filters combined
GET .../termo/tomate?departamento=4&secao=163&em_oferta=true&orderby=produto.preco:asc&page=1
```

---

## Supporting Endpoints

### Get Available Filters for a Search

```
GET /api-admin/v1/org/25/filial/1/centro_distribuicao/1/loja/buscas/filtro/{busca_id}
```

- Returns available filters for a search
- `busca_id` is returned in the initial search response (`data.busca_id`)
- Can include current filters to get updated options:

```
GET .../buscas/filtro/1454?departamento=4&orderby=produto.preco:asc
```

### Quick Search (Autocomplete)

```
GET /api-admin/v1/org/25/filial/1/centro_distribuicao/1/loja/buscas/produtos/termo/{search_term}/rapida
```

### Get Department Tree

```
GET /api-admin/v1/org/25/filial/1/centro_distribuicao/1/loja/classificacoes_mercadologicas/departamentos/arvore
```

- Returns full hierarchy of departments and sections with their IDs

---

## API Behavior Observations

1. **Filter Cascading**: Applying filters updates available options via `/buscas/filtro/` endpoint
2. **Two-Step Process**: Website makes search request → gets `busca_id` → fetches available filters
3. **Default Page Size**: ~40 items per page (not configurable)
4. **Filter Combination**: Multiple filters can be combined with `&`

---

## Parameters Tested (NOT Working)

- `limit`, `per_page`, `pageSize` - Pagination size is fixed
- `filtros[classificacao_mercadologica_id][]` - Wrong syntax, use `secao` instead
- `filtros[em_oferta]` - Wrong syntax, use `em_oferta=true` directly
- `marca` - Brand filter not directly supported (may need different endpoint)
- `preco_min`, `preco_max` - Price range not directly supported via URL params
