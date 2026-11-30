# Brasão: catálogo

Lojas, departamentos e busca de produtos. Consultas públicas, sem token.

> Validação de 29/11/2026 (fonte: consulta): as três consultas abaixo, rodadas como estão escritas, devolvem dados.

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

---

## Tipos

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
address: Address
coordinates: LatLng
departments: [Department!]
```

### Product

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
wholesale: Wholesale
clubSale: ClubSale
```

### Department

```
id: ID!
name: String!
slug: String!
avatarImage: String
menuImage: String
children: [Department!]
```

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

### Listar lojas

```bash
curl -X POST "https://fed-gateway.mercafacil.com/graphql" \
  -H "Content-Type: application/json" \
  -H "x-custom-origin: brasao.com.br" \
  -d '{"query":"query { stores { id name slug address { city { name } } } }"}'
```

### Buscar produtos

```bash
curl -X POST "https://fed-gateway.mercafacil.com/graphql" \
  -H "Content-Type: application/json" \
  -H "x-custom-origin: brasao.com.br" \
  -d '{"query":"query { ecommerceProducts(storeId: \"1\", page: 1, pageSize: 5, search: \"cafe\") { records products { id name price } } }"}'
```

### Listar departamentos

```bash
curl -X POST "https://fed-gateway.mercafacil.com/graphql" \
  -H "Content-Type: application/json" \
  -H "x-custom-origin: brasao.com.br" \
  -d '{"query":"query { store(id: \"1\") { departments { id name slug children { id name } } } }"}'
```

### Produtos por departamento

```bash
curl -X POST "https://fed-gateway.mercafacil.com/graphql" \
  -H "Content-Type: application/json" \
  -H "x-custom-origin: brasao.com.br" \
  -d '{"query":"query { ecommerceProducts(storeId: \"1\", page: 1, pageSize: 10, departmentId: \"42\", sortBy: LOWER_PRICE) { products { name price } } }"}'
```

---
