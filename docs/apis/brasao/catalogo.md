# Brasão: catálogo

Lojas, departamentos e busca de produtos. Consultas públicas, sem token.

> Validação de 29/11/2026 (fonte: consulta): as três consultas abaixo, rodadas como estão escritas, devolvem dados.

---

## stores

Lista todas as lojas disponíveis.

| Argumento        | Tipo      | Obrigatório |
| ---------------- | --------- | ----------- |
| `coordinates`    | `LatLng`  | Não         |
| `postalCode`     | `String`  | Não         |
| `pickup`         | `Boolean` | Não         |
| `addressId`      | `String`  | Não         |
| `showOnHomepage` | `Boolean` | Não         |

```graphql
query {
  stores(showOnHomepage: true) {
    id
    name
    slug
    phone
    whatsapp
    hasDelivery
    hasPickUp
    address {
      street
      number
      neighborhood
      city {
        name
        state {
          name
          federativeUnit
        }
      }
    }
  }
}
```

---

## store

Retorna detalhes de uma loja específica com seus departamentos.

| Argumento | Tipo     | Obrigatório |
| --------- | -------- | ----------- |
| `id`      | `String` | Não\*       |
| `slug`    | `String` | Não\*       |

\*Pelo menos um dos dois é necessário.

```graphql
query {
  store(id: "1") {
    id
    departments {
      id
      name
      slug
      avatarImage
      menuImage
      children {
        id
        name
        slug
      }
    }
  }
}
```

---

## ecommerceProducts

Busca produtos com filtros, ordenação e paginação.

| Argumento      | Tipo                     | Obrigatório |
| -------------- | ------------------------ | ----------- |
| `storeId`      | `String!`                | **Sim**     |
| `page`         | `Int!`                   | **Sim**     |
| `pageSize`     | `Int!`                   | **Sim**     |
| `departmentId` | `String`                 | Não         |
| `brandIds`     | `[String!]`              | Não         |
| `search`       | `String`                 | Não         |
| `sortBy`       | `ProductSortByType`      | Não         |
| `price`        | `ProductPriceRangeInput` | Não         |
| `slugPage`     | `String`                 | Não         |

**`sortBy` valores:** `RELEVANCE`, `LOWER_PRICE`, `HIGHER_PRICE`, `ALPHABETICAL_ASC`, `ALPHABETICAL_DESC` (validados em 29/11/2026 na API e no JavaScript do site; os nomes antigos `PRICE_ASC`, `PRICE_DESC`, `NAME_ASC` e `NAME_DESC` dão 400)

```graphql
query {
  ecommerceProducts(storeId: "1", page: 1, pageSize: 10, search: "cafe") {
    page
    records
    products {
      id
      modelId
      name
      slug
      image
      price
      priceWithDiscount
      discount
      brand
      department
      stock
      weighable
      unitOfMeasurement {
        name
        abbreviation
      }
      wholesale {
        price
        minimunQuantity
      }
      clubSale {
        minimunQuantity
        maximunQuantity
        discount
        price
        priceWithDiscount
        endDate
      }
    }
    meta {
      brands {
        id
        name
      }
      price {
        minimumPrice
        maximumPrice
      }
    }
  }
}
```

Notas (fonte: consulta, 30/11/2026, loja 1):

- `priceWithDiscount`: em promoção é menor que `price` e `discount` é maior que 0. Sem promoção vem igual a `price` ou `0`, com `discount` `0`.
- `sortBy: LOWER_PRICE` ordena pelo `price` cheio e ignora `priceWithDiscount` e `wholesale`: um item em promoção a 1,99 (preço cheio 3,49) não vem no topo.
- Em produto pesável (`weighable`) o preço é por kg (fonte: pedido real, 30/11/2026: item vendido por kg com quantidade 0,3).
- Filtro `price` (`ProductPriceRangeInput`, com `minimumPrice` e `maximumPrice`, ambos `Float!`; busca "sabonete", 184 registros sem filtro): só é aplicado quando os dois limites são inteiros e maiores que 0 (`{3,4}` devolve 30 registros, de 3,49 a 3,99). Com limite decimal ou zero a API ignora o filtro sem erro e devolve tudo; com um limite só responde 400 `missing input value`. Usa o `price` cheio, não o `priceWithDiscount`. O servidor contorna o filtro; ver [ARCHITECTURE.md](../../ARCHITECTURE.md#tools-e-suporte-por-mercado).

---

## ecommerceProduct

Um produto só (fonte: consulta, 29/11/2026). Assinatura: `ecommerceProduct(id: ID, modelId: ID, storeId: ID)`, retorno `EcommerceProduct`. Os três são `ID` anulável (não obrigatórios); variáveis `String` dão 400 `invalid query`.

| Forma | Resultado |
| --- | --- |
| `id` (`storeId` opcional) | produto |
| `modelId` + `storeId` | produto |
| `modelId` sem `storeId` | erro `Field storeId is required` |

O app usa `ecommerceProduct(id: ID!)`. Serve para resolver o `modelId` dos itens de [listas](listas.md).

Um produto que saiu do catálogo devolve `data.ecommerceProduct: null` com o erro `Product #<id> not found` (fonte: consulta, 29/11/2026). Um item de pedido cujo produto saiu do catálogo cai nesse caso (ver [pedidos.md](pedidos.md#orders-query)).

---

## Tipos

Nomes reais pelo `__typename` (fonte: consulta, 29/11/2026). As listas de campos são parciais: o app usa também `departmentId`, `departmentSlug` e `description` em `EcommerceProduct`. `children` de `StoreDepartment` é `[ChildDepartment!]` (fonte: consulta, 29/11/2026).

---

### Store

```
id: ID!
ecommerceId: String
name: String!
slug: String!
cnpj: String
phone: String
whatsapp: String
hasDelivery: Boolean
hasPickUp: Boolean
hasOnlinePayment: Boolean
active: Boolean
logo: String
address: StoreAddress
coordinates: Coordinates
departments: [StoreDepartment!]
```

---

### EcommerceProduct

```
id: ID!
modelId: String
name: String!
slug: String!
image: String
price: Float!
priceWithDiscount: Float
code: String
quantityDescription: String
discount: Float
initialWeight: Float
incrementalWeight: Float
brand: String
department: String
stock: Int
limitSaleCart: Int
weighable: Boolean
expiration: Boolean
expirationDate: String
unitOfMeasurement: UnitOfMeasurement
variants: [ProductVariant!]
wholesale: [WholesalePrice]
clubSale: ClubSale
```

---

### WholesalePrice

Preço de atacado de um produto: vale a partir de uma quantidade mínima de itens. `wholesale` de `EcommerceProduct` é uma lista desses itens, `[]` sem atacado (fonte: consulta, 30/11/2026). Exemplos: refrigerante de 2 L com `price` 7,99, `priceWithDiscount` 0 e `wholesale` `[{price: 6,59, minimunQuantity: 6}]`; lata de 350 ml com `price` 3,99, `priceWithDiscount` 3,69 e `wholesale` `[{price: 3,07, minimunQuantity: 12}]`.

```
price: Float
minimunQuantity: Float
```

Os nomes vêm da API (`minimunQuantity` com essa grafia); os tipos escalares são inferência. O carrinho aplica o atacado sozinho, por produto, e ele substitui a promoção em vez de somar (ver [carrinho.md](carrinho.md#cart-query)). Numa varredura de cerca de 5000 produtos (26 buscas, até 5 páginas cada; fonte: consulta, 30/11/2026), 46 têm `wholesale` e nenhum é pesável: a unidade de `minimunQuantity` em pesáveis não foi verificada, por falta de caso.

---

### ClubSale

Oferta do clube de um produto (`clubSale` de `EcommerceProduct`). Veio `null` em todos os produtos consultados em 30/11/2026 (fonte: consulta); não foi validado com valor. Os campos são os da query de [carrinho.md](carrinho.md#addorupdatecartitem-mutation); os tipos escalares são inferência.

```
minimunQuantity
maximunQuantity
discount
price
priceWithDiscount
endDate
```

---

### StoreDepartment

```
id: ID!
name: String!
slug: String!
avatarImage: String
menuImage: String
children: [ChildDepartment!]
```

---

### ProductSortByType (enum)

```
RELEVANCE
LOWER_PRICE
HIGHER_PRICE
ALPHABETICAL_ASC
ALPHABETICAL_DESC
```

---

## Exemplos cURL

---

### Listar lojas

```bash
curl -X POST "https://fed-gateway.mercafacil.com/graphql" \
  -H "Content-Type: application/json" \
  -H "x-custom-origin: brasao.com.br" \
  -d '{"query":"query { stores { id name slug address { city { name } } } }"}'
```

---

### Buscar produtos

```bash
curl -X POST "https://fed-gateway.mercafacil.com/graphql" \
  -H "Content-Type: application/json" \
  -H "x-custom-origin: brasao.com.br" \
  -d '{"query":"query { ecommerceProducts(storeId: \"1\", page: 1, pageSize: 5, search: \"cafe\") { records products { id name price } } }"}'
```

---

### Listar departamentos

```bash
curl -X POST "https://fed-gateway.mercafacil.com/graphql" \
  -H "Content-Type: application/json" \
  -H "x-custom-origin: brasao.com.br" \
  -d '{"query":"query { store(id: \"1\") { departments { id name slug children { id name } } } }"}'
```

---

### Produtos por departamento

```bash
curl -X POST "https://fed-gateway.mercafacil.com/graphql" \
  -H "Content-Type: application/json" \
  -H "x-custom-origin: brasao.com.br" \
  -d '{"query":"query { ecommerceProducts(storeId: \"1\", page: 1, pageSize: 10, departmentId: \"42\", sortBy: LOWER_PRICE) { products { name price } } }"}'
```

---
