# Brasão Supermercados - GraphQL API

## Endpoint

```
POST https://fed-gateway.mercafacil.com/graphql
```

## Headers Obrigatórios

| Header            | Valor              |
| ----------------- | ------------------ |
| `Content-Type`    | `application/json` |
| `x-custom-origin` | `brasao.com.br`    |

---

## Queries Públicas

### stores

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

### store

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

### ecommerceProducts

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

**`sortBy` valores:** `RELEVANCE`, `PRICE_ASC`, `PRICE_DESC`, `NAME_ASC`, `NAME_DESC`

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

### ecommerceFlyers

Retorna encartes/folhetos promocionais da loja.

| Argumento | Tipo | Obrigatório |
| --------- | ---- | ----------- |
| `storeId` | `ID` | Não         |

```graphql
query {
  ecommerceFlyers(storeId: "1") {
    id
    slug
    name
    images {
      url
      order
    }
    initialDate
    finalDate
  }
}
```

---

### recipes

Lista receitas disponíveis.

| Argumento   | Tipo     | Obrigatório |
| ----------- | -------- | ----------- |
| `storeSlug` | `String` | Não         |
| `pageSize`  | `Int`    | Não         |

```graphql
query {
  recipes(storeSlug: "avenida", pageSize: 10) {
    records
    recipes {
      slug
    }
  }
}
```

---

### dynamicForms

Lista formulários dinâmicos da loja.

| Argumento | Tipo | Obrigatório |
| --------- | ---- | ----------- |
| `storeId` | `ID` | Não         |

```graphql
query {
  dynamicForms(storeId: "1") {
    id
    name
    description
    displayFooter
    slug
  }
}
```

---

### ecommercePages

Retorna páginas institucionais (FAQ, parceiros, links externos, etc).

| Argumento          | Tipo      | Obrigatório |
| ------------------ | --------- | ----------- |
| `ecommerceStoreId` | `String!` | **Sim**     |

```graphql
query {
  ecommercePages(ecommerceStoreId: "1") {
    ecommerceId
    active
    type
    pageData {
      ... on PageDataDefault {
        title
        description
        text
      }
      ... on PageDataOtherPage {
        title
        slug
        description
        text
      }
      ... on PageDataExternalLink {
        name
        url
        order
        targetBlank
      }
      ... on PageDataPartner {
        partners {
          name
          url
          image
          order
        }
      }
      ... on PageDataFaq {
        questions {
          question
          response
          order
        }
      }
    }
  }
}
```

---

### hasProductsOffersClub

Verifica se a loja tem ofertas do clube.

| Argumento | Tipo | Obrigatório |
| --------- | ---- | ----------- |
| `storeId` | `ID` | Não         |

```graphql
query {
  hasProductsOffersClub(storeId: "1") {
    exists
  }
}
```

---

### appTerms

Retorna termos de uso do aplicativo.

| Argumento | Tipo | Obrigatório |
| --------- | ---- | ----------- |
| -         | -    | -           |

```graphql
query {
  appTerms {
    version
    content
    type
    label
  }
}
```

---

### featuredLinks

Links em destaque (banners, promoções).

| Argumento          | Tipo      | Obrigatório |
| ------------------ | --------- | ----------- |
| `ecommerceStoreId` | `String!` | **Sim**     |

```graphql
query {
  featuredLinks(ecommerceStoreId: "1") {
    ecommerceId
    name
    active
    order
    image
    type
    action {
      ... on ActionViewDepartment {
        departmentId
        slug
      }
      ... on ActionExternalLink {
        to
      }
      ... on ActionViewProduct {
        productId
        modelId
        slug
      }
      ... on ActionSearch {
        search
        sortBy
      }
    }
  }
}
```

---

### homeNotifications

Notificações exibidas na home.

| Argumento | Tipo | Obrigatório |
| --------- | ---- | ----------- |
| -         | -    | -           |

```graphql
query {
  homeNotifications {
    storeId
    storeEcommerceId
    ecommerceId
    name
    text
    order
    image
    link
    initialDate
    finalDate
    active
    type
    action {
      ... on ActionViewDepartment {
        departmentId
        slug
      }
      ... on ActionExternalLink {
        to
      }
      ... on ActionViewProduct {
        productId
        modelId
        slug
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
PRICE_ASC
PRICE_DESC
NAME_ASC
NAME_DESC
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
  -d '{"query":"query { ecommerceProducts(storeId: \"1\", page: 1, pageSize: 10, departmentId: \"42\", sortBy: PRICE_ASC) { products { name price } } }"}'
```

---

## IDs de Lojas

| ID  | Nome               | Slug      |
| --- | ------------------ | --------- |
| 1   | Brasão Avenida     | avenida   |
| 2   | Brasão Centro      | centro    |
| 3   | Brasão Florais     | florais   |
| 4   | Brasão Village     | village   |
| 5   | Brasão Efapi       | efapi     |
| 6   | Brasão Palmital    | palmital  |
| 7   | Brasão Belvedere   | belvedere |
| 8   | Brasão Mão de Vaca | maodevaca |

---

## Fluxo Autenticado (Checkout)

### Autenticação - login

Realiza login do usuário e retorna token JWT.

| Argumento  | Tipo      | Obrigatório |
| ---------- | --------- | ----------- |
| `username` | `String!` | **Sim**     |
| `password` | `String!` | **Sim**     |

**Headers de resposta importantes:**

- `set-cookie` contém o token de sessão (geralmente não presente neste endpoint, mas verifique)

```graphql
mutation login($username: String!, $password: String!) {
  login(username: $username, password: $password) {
    accessToken
    refreshToken {
      token
    }
    consumer {
      id
      name
      email
      phone
    }
  }
}
```

**Variáveis:**

```json
{
  "username": "<CPF>",
  "password": "<senha>"
}
```

---

### Carrinho - addItemToCart

Adiciona um produto ao carrinho.

| Argumento   | Tipo      | Obrigatório |
| ----------- | --------- | ----------- |
| `storeId`   | `String!` | **Sim**     |
| `productId` | `String!` | **Sim**     |
| `quantity`  | `Int!`    | **Sim**     |

```graphql
mutation addItemToCart(
  $storeId: String!
  $productId: String!
  $quantity: Int!
) {
  addItemToCart(storeId: $storeId, productId: $productId, quantity: $quantity) {
    id
    items {
      id
      productId
      name
      quantity
      unitPrice
      totalPrice
    }
    totals {
      subtotal
      total
    }
  }
}
```

---

### Carrinho - updateCartItem

Atualiza a quantidade de um item no carrinho.

| Argumento  | Tipo      | Obrigatório |
| ---------- | --------- | ----------- |
| `itemId`   | `String!` | **Sim**     |
| `quantity` | `Int!`    | **Sim**     |

```graphql
mutation updateCartItem($itemId: String!, $quantity: Int!) {
  updateCartItem(itemId: $itemId, quantity: $quantity) {
    id
    items {
      id
      quantity
      totalPrice
    }
    totals {
      subtotal
      total
    }
  }
}
```

---

### Carrinho - removeCartItem

Remove um item do carrinho.

| Argumento | Tipo      | Obrigatório |
| --------- | --------- | ----------- |
| `itemId`  | `String!` | **Sim**     |

```graphql
mutation removeCartItem($itemId: String!) {
  removeCartItem(itemId: $itemId) {
    id
    items {
      id
    }
    totals {
      subtotal
      total
    }
  }
}
```

---

### Carrinho - cart

Obtém o carrinho atual do usuário.

| Argumento | Tipo      | Obrigatório |
| --------- | --------- | ----------- |
| `storeId` | `String!` | **Sim**     |

```graphql
query cart($storeId: String!) {
  cart(storeId: $storeId) {
    id
    items {
      id
      productId
      name
      image
      quantity
      unitPrice
      totalPrice
    }
    totals {
      subtotal
      shipping
      discount
      total
    }
    deliveryType
    address {
      id
      street
      number
      neighborhood
      postalCode
    }
  }
}
```

---

### Checkout - deliverySlots

Obtém os horários de entrega disponíveis.

| Argumento      | Tipo      | Obrigatório |
| -------------- | --------- | ----------- |
| `storeId`      | `String!` | **Sim**     |
| `deliveryType` | `String!` | **Sim**     |
| `addressId`    | `String`  | Não         |

```graphql
query deliverySlots(
  $storeId: String!
  $deliveryType: String!
  $addressId: String
) {
  deliverySlots(
    storeId: $storeId
    deliveryType: $deliveryType
    addressId: $addressId
  ) {
    date
    slots {
      id
      startTime
      endTime
      available
    }
  }
}
```

**Valores de deliveryType:** `DELIVERY`, `PICKUP`

---

### Checkout - selectDeliverySlot

Seleciona o horário de entrega.

| Argumento | Tipo      | Obrigatório |
| --------- | --------- | ----------- |
| `slotId`  | `String!` | **Sim**     |

```graphql
mutation selectDeliverySlot($slotId: String!) {
  selectDeliverySlot(slotId: $slotId) {
    id
    deliverySlot {
      date
      startTime
      endTime
    }
  }
}
```

---

### Checkout - paymentMethods

Lista métodos de pagamento disponíveis.

| Argumento     | Tipo      | Obrigatório |
| ------------- | --------- | ----------- |
| `storeId`     | `String!` | **Sim**     |
| `paymentType` | `String!` | **Sim**     |

```graphql
query paymentMethods($storeId: String!, $paymentType: String!) {
  paymentMethods(storeId: $storeId, paymentType: $paymentType) {
    id
    name
    type
    brand
    icon
  }
}
```

**Valores de paymentType:** `ONLINE`, `ON_DELIVERY`

---

### Checkout - selectPaymentMethod

Seleciona o método de pagamento.

| Argumento         | Tipo      | Obrigatório |
| ----------------- | --------- | ----------- |
| `paymentMethodId` | `String!` | **Sim**     |

```graphql
mutation selectPaymentMethod($paymentMethodId: String!) {
  selectPaymentMethod(paymentMethodId: $paymentMethodId) {
    id
    paymentMethod {
      id
      name
    }
  }
}
```

---

### Checkout - addresses

Lista endereços do usuário.

```graphql
query addresses {
  addresses {
    id
    street
    number
    complement
    neighborhood
    city
    state
    postalCode
    isDefault
  }
}
```

---

### Checkout - createOrder

Finaliza o pedido (cria a ordem).

```graphql
mutation createOrder {
  createOrder {
    id
    orderNumber
    status
    total
    createdAt
    items {
      productName
      quantity
      unitPrice
    }
    deliverySlot {
      date
      startTime
      endTime
    }
    paymentMethod {
      name
    }
  }
}
```

> ⚠️ **ATENÇÃO**: Esta mutation cria um pedido real. Use com cuidado.

---

## Fluxo Completo de Compra

### 1. Autenticação

```bash
# Login com CPF e senha
curl -X POST "https://fed-gateway.mercafacil.com/graphql" \
  -H "Content-Type: application/json" \
  -H "x-custom-origin: brasao.com.br" \
  -d '{"query":"mutation { signIn(document: \"<CPF>\", password: \"<senha>\") { accessToken consumer { name } } }"}'
```

### 2. Adicionar ao Carrinho

```bash
curl -X POST "https://fed-gateway.mercafacil.com/graphql" \
  -H "Content-Type: application/json" \
  -H "x-custom-origin: brasao.com.br" \
  -H "Authorization: Bearer <TOKEN>" \
  -d '{"query":"mutation { addItemToCart(storeId: \"1\", productId: \"2119\", quantity: 5) { id totals { total } } }"}'
```

### 3. Selecionar Horário de Entrega

```bash
curl -X POST "https://fed-gateway.mercafacil.com/graphql" \
  -H "Content-Type: application/json" \
  -H "x-custom-origin: brasao.com.br" \
  -H "Authorization: Bearer <TOKEN>" \
  -d '{"query":"mutation { selectDeliverySlot(slotId: \"SLOT_ID\") { id } }"}'
```

### 4. Selecionar Pagamento

```bash
curl -X POST "https://fed-gateway.mercafacil.com/graphql" \
  -H "Content-Type: application/json" \
  -H "x-custom-origin: brasao.com.br" \
  -H "Authorization: Bearer <TOKEN>" \
  -d '{"query":"mutation { selectPaymentMethod(paymentMethodId: \"PIX_DELIVERY\") { id } }"}'
```

### 5. Finalizar Pedido

```bash
curl -X POST "https://fed-gateway.mercafacil.com/graphql" \
  -H "Content-Type: application/json" \
  -H "x-custom-origin: brasao.com.br" \
  -H "Authorization: Bearer <TOKEN>" \
  -d '{"query":"mutation { createOrder { id orderNumber status } }"}'
```

---

## Métodos de Pagamento Observados

### Pagamento na Entrega

| ID                | Nome                        |
| ----------------- | --------------------------- |
| PIX_DELIVERY      | PIX na entrega              |
| CREDIT_VISA       | Cartão de Crédito - Visa    |
| CREDIT_MASTERCARD | Cartão Crédito - Mastercard |
| CREDIT_ELO        | Cartão Crédito - ELO        |
| CREDIT_AMERICAN   | Cartão Crédito - Amex       |
| CREDIT_DINERS     | Cartão Crédito - Diners     |
| CREDIT_CABAL      | Cartão Crédito - Cabal      |
| DEBIT             | Cartão de Débito            |

### Pagamento Online

Requer tokenização de cartão de crédito.

---

## Configurações de Entrega

| Parâmetro      | Valor    |
| -------------- | -------- |
| Pedido mínimo  | R$ 30,00 |
| Frete Normal   | R$ 12,00 |
| Frete Expresso | R$ 18,00 |

> Valores podem variar por loja e endereço.

---

## ✅ Operations Reais Capturadas (via Interceptor)

Esta seção contém as queries e mutations **exatas** capturadas diretamente do browser durante navegação autenticada.

### AddOrUpdateCartItem (Mutation Real)

Adiciona ou atualiza um item no carrinho. Esta é a mutation real usada pelo site.

**Input Type:** `AddOrUpdateCartItemInput`

| Campo       | Tipo     | Obrigatório |
| ----------- | -------- | ----------- |
| `productId` | `String` | **Sim**     |
| `quantity`  | `Int`    | **Sim**     |
| `storeId`   | `String` | **Sim**     |

**Mutation Completa:**

```graphql
mutation AddOrUpdateCartItem($data: AddOrUpdateCartItemInput!) {
  addOrUpdateCartItem(data: $data) {
    __typename
    cartItem {
      __typename
      id
      quantity
      price
      discount
      acceptSimilar
      remarks
      variant {
        id
        percentage
        name
        default
        __typename
      }
      product {
        id
        modelId
        name
        slug
        image
        price
        priceWithDiscount
        code
        discount
        quantityDescription
        initialWeight
        incrementalWeight
        brand
        department
        stock
        limitSaleCart
        weighable
        wholesale {
          price
          minimunQuantity
          __typename
        }
        clubSale {
          minimunQuantity
          maximunQuantity
          discount
          price
          priceWithDiscount
          endDate
          __typename
        }
        unitOfMeasurement {
          name
          abbreviation
          __typename
        }
        variants {
          name
          percentage
          default
          id
          __typename
        }
        __typename
      }
    }
  }
}
```

**Variáveis de Exemplo:**

```json
{
  "data": {
    "productId": "23408",
    "quantity": 1,
    "storeId": "1"
  }
}
```

---

### Cart (Query Real)

Obtém todos os dados do carrinho de compras. Esta é a query real completa usada pelo site.

**Argumentos:**

| Campo     | Tipo  | Obrigatório |
| --------- | ----- | ----------- |
| `storeId` | `ID!` | **Sim**     |

**Query Completa:**

```graphql
query Cart($storeId: ID!) {
  cart(storeId: $storeId) {
    id: consumerId
    uponDeliveryPaymentMethod
    scheduledDate
    initialScheduledTime
    finalScheduledTime
    onlinePaymentMethod
    uponDeliveryPaymentMethod
    deliveryType
    paymentType
    receiverName
    onlinePaymentMethod
    cardBrand
    changeFor
    remarks
    consumerId
    storeId
    shippingType
    shippingTypeId
    pickUpScheduledTimeId
    deliveryScheduledTimeId
    updatedAt
    cartTotalValue
    valueOfNonExistentProducts
    shippingCost
    deliveryFee
    pickUpFee
    couponDiscountValue
    couponPercentage
    coupon
    freeShippingCoupon
    checkOutTotalValue
    checkOutTotalValueWithShipping
    subTotal
    ecommerceFee
    ecommerceFeeValue
    valuePaymentReservation
    quantityOfItems
    cartItems {
      __typename
      id
      quantity
      price
      discount
      acceptSimilar
      remarks
      variant {
        id
        percentage
        name
        default
        __typename
      }
      product {
        id
        modelId
        name
        slug
        image
        price
        priceWithDiscount
        code
        discount
        quantityDescription
        initialWeight
        incrementalWeight
        brand
        department
        stock
        limitSaleCart
        weighable
        wholesale {
          price
          minimunQuantity
          __typename
        }
        clubSale {
          minimunQuantity
          maximunQuantity
          discount
          price
          priceWithDiscount
          endDate
          __typename
        }
        unitOfMeasurement {
          name
          abbreviation
          __typename
        }
        variants {
          name
          percentage
          default
          id
          __typename
        }
        __typename
      }
    }
    deliveryAddress {
      addressType
      cityId
      complement
      id
      neighborhood
      number
      postalCode
      street
      __typename
    }
    minimumCouponValue
    changedCartItems {
      __typename
      ... on RemovedCartItemChange {
        product {
          name
          __typename
        }
        __typename
      }
      ... on UpdatedCartItemChange {
        product {
          name
          __typename
        }
        updates {
          __typename
          ... on PriceCartItemUpdate {
            fromPrice
            toPrice
            __typename
          }
          ... on QuantityCartItemUpdate {
            fromQuantity
            toQuantity
            __typename
          }
        }
        __typename
      }
    }
    __typename
  }
}
```

**Variáveis de Exemplo:**

```json
{
  "storeId": "1"
}
```

---

### SaveCartDeliveryType (Mutation Real - Checkout)

Define o tipo de entrega (DELIVERY ou PICK_UP) no carrinho.

**Argumentos:**

| Campo          | Tipo                | Obrigatório |
| -------------- | ------------------- | ----------- |
| `storeId`      | `ID!`               | **Sim**     |
| `deliveryType` | `CartDeliveryType!` | **Sim**     |
| `addressId`    | `ID`                | Não         |

**Valores de `CartDeliveryType`:** `DELIVERY`, `PICK_UP`

**Mutation Completa:**

```graphql
mutation SaveCartDeliveryType(
  $storeId: ID!
  $deliveryType: CartDeliveryType!
  $addressId: ID
) {
  saveCartDeliveryType(
    storeId: $storeId
    deliveryType: $deliveryType
    addressId: $addressId
  ) {
    availableRegions {
      id
      name
      isValid
      minimumAmount
      __typename
    }
    message
    __typename
  }
}
```

**Variáveis de Exemplo:**

```json
{
  "deliveryType": "PICK_UP",
  "storeId": "1",
  "addressId": "<address-id>"
}
```

---

### SaveCartPickUpSchedule (Mutation Real - Checkout)

Salva o horário de retirada selecionado.

**Argumentos:**

| Campo          | Tipo  | Obrigatório |
| -------------- | ----- | ----------- |
| `storeId`      | `ID!` | **Sim**     |
| `timeRangeId`  | `ID!` | **Sim**     |
| `receiverName` | `ID`  | Não         |

**Mutation Completa:**

```graphql
mutation SaveCartPickUpSchedule(
  $storeId: ID!
  $timeRangeId: ID!
  $receiverName: ID
) {
  saveCartPickUpSchedule(
    storeId: $storeId
    timeRangeId: $timeRangeId
    receiverName: $receiverName
  ) {
    message
    __typename
  }
}
```

**Variáveis de Exemplo:**

```json
{
  "storeId": "1",
  "timeRangeId": "38",
  "receiverName": "Matheus Henrique"
}
```

---

### SaveCartOfflinePaymentMethod (Mutation Real - Checkout)

Define o método de pagamento offline (pagamento na entrega/retirada).

**Argumentos:**

| Campo             | Tipo     | Obrigatório |
| ----------------- | -------- | ----------- |
| `storeId`         | `ID!`    | **Sim**     |
| `paymentMethodId` | `ID!`    | **Sim**     |
| `changeFor`       | `Float!` | **Sim**     |

**Mutation Completa:**

```graphql
mutation SaveCartOfflinePaymentMethod(
  $storeId: ID!
  $paymentMethodId: ID!
  $changeFor: Float!
) {
  saveCartOfflinePaymentMethod(
    storeId: $storeId
    paymentMethodId: $paymentMethodId
    changeFor: $changeFor
  ) {
    message
    __typename
  }
}
```

**Variáveis de Exemplo:**

```json
{
  "storeId": "1",
  "paymentMethodId": "24",
  "changeFor": 0
}
```

> `paymentMethodId: "24"` corresponde a PIX na retirada.

---

### CartPickUpSchedule (Query Real - Checkout)

Obtém os horários de retirada disponíveis.

**Argumentos:**

| Campo     | Tipo  | Obrigatório |
| --------- | ----- | ----------- |
| `storeId` | `ID!` | **Sim**     |

**Query Completa:**

```graphql
query CartPickUpSchedule($storeId: ID!) {
  cartPickUpSchedule(storeId: $storeId) {
    scheduleDates {
      date
      scheduleTimeRanges {
        disabled
        fromTime
        id
        price
        toTime
        __typename
      }
      __typename
    }
    __typename
  }
}
```

**Variáveis de Exemplo:**

```json
{
  "storeId": "1"
}
```

---

### AllPaymentMethods (Query Real - Checkout)

Lista todos os métodos de pagamento disponíveis (online e offline).

**Argumentos:**

| Campo     | Tipo  | Obrigatório |
| --------- | ----- | ----------- |
| `storeId` | `ID!` | **Sim**     |

**Query Completa:**

```graphql
query AllPaymentMethods($storeId: ID!) {
  cartOnlinePaymentMethods(storeId: $storeId) {
    paymentMethods {
      id
      installments
      name
      paymentBeforeOrder
      saveCardEnabled
      __typename
    }
    savedCards {
      id
      brand
      expirationDate
      cardNumber
      image
      __typename
    }
    __typename
  }
  cartOfflinePaymentMethods(storeId: $storeId) {
    paymentMethods {
      id
      name
      image
      message
      acceptChange
      __typename
    }
    __typename
  }
}
```

---

### CartDeliveryTypes (Query Real - Checkout)

Obtém os tipos de entrega disponíveis.

**Argumentos:**

| Campo       | Tipo  | Obrigatório |
| ----------- | ----- | ----------- |
| `storeId`   | `ID!` | **Sim**     |
| `addressId` | `ID`  | Não         |

**Query Completa:**

```graphql
query CartDeliveryTypes($storeId: ID!, $addressId: ID) {
  cartDeliveryTypes(storeId: $storeId, addressId: $addressId) {
    deliveryTypes {
      deliversAddress
      deliveryType
      minPrice
      __typename
    }
    __typename
  }
}
```

---

### SaveCartRemarks (Mutation Real - Checkout)

Salva observações/comentários no carrinho.

**Argumentos:**

| Campo     | Tipo      | Obrigatório |
| --------- | --------- | ----------- |
| `storeId` | `ID!`     | **Sim**     |
| `remarks` | `String!` | **Sim**     |

**Mutation Completa:**

```graphql
mutation SaveCartRemarks($storeId: ID!, $remarks: String!) {
  saveCartRemarks(storeId: $storeId, remarks: $remarks) {
    message
    __typename
  }
}
```

**Variáveis de Exemplo:**

```json
{
  "storeId": "1",
  "remarks": "Teste de observação - favor colocar itens separados"
}
```

---

### CreateCartOrder (Mutation Real - Finalização do Pedido)

Cria o pedido a partir do carrinho. Esta é a mutation que finaliza a compra.

**Argumentos:**

| Campo                | Tipo                 | Obrigatório |
| -------------------- | -------------------- | ----------- |
| `storeId`            | `ID!`                | **Sim**     |
| `sessionId`          | `String!`            | **Sim**     |
| `card`               | `CardInput`          | Não         |
| `installments`       | `Int`                | Não         |
| `receiptDocumentNo`  | `String`             | Não         |
| `receiptAddress`     | `String`             | Não         |
| `tokenizedCard`      | `TokenizedCardInput` | Não         |
| `paymentReservation` | `Boolean`            | Não         |
| `alternativeLabel`   | `Boolean`            | Não         |

**Mutation Completa:**

```graphql
mutation CreateCartOrder(
  $storeId: ID!
  $sessionId: String!
  $card: CardInput
  $installments: Int
  $receiptDocumentNo: String
  $receiptAddress: String
  $tokenizedCard: TokenizedCardInput
  $paymentReservation: Boolean
  $alternativeLabel: Boolean
) {
  createCartOrder(
    storeId: $storeId
    sessionId: $sessionId
    card: $card
    installments: $installments
    receiptDocumentNo: $receiptDocumentNo
    receiptAddress: $receiptAddress
    tokenizedCard: $tokenizedCard
    paymentReservation: $paymentReservation
    alternativeLabel: $alternativeLabel
  ) {
    copyAndPasteLink
    message
    orderId
    qrcode
    redirectUrl
    __typename
  }
}
```

**Variáveis de Exemplo (PIX na retirada):**

```json
{
  "sessionId": "00000000-0000-0000-0000-000000000000",
  "storeId": "1",
  "card": null,
  "installments": null,
  "receiptAddress": "<address-id>",
  "receiptDocumentNo": "000.000.000-00",
  "alternativeLabel": false,
  "paymentReservation": false,
  "tokenizedCard": null
}
```

> ⚠️ **ATENÇÃO**: Esta mutation cria um pedido real. Use com cuidado.

---

### SetCartItemRemarks (Mutation Real - Observação por Item)

Define uma observação para um item específico do carrinho (ex: "sem pele", "bem passado").

**Input Type:** `SetCartItemRemarksInput`

| Campo      | Tipo     | Obrigatório |
| ---------- | -------- | ----------- |
| `itemId`   | `String` | **Sim**     |
| `remarks`  | `String` | **Sim**     |
| `storeId`  | `String` | **Sim**     |

> `itemId` é o ID do **item no carrinho** (retornado por `cart.cartItems[].id`), não o ID do produto.

**Mutation Completa:**

```graphql
mutation SetCartItemRemarks($data: SetCartItemRemarksInput!) {
  setCartItemRemarks(data: $data) {
    message
    __typename
  }
}
```

**Variáveis de Exemplo:**

```json
{
  "data": {
    "itemId": "671158",
    "remarks": "Devem ter sido vegetarianos em vida",
    "storeId": "1"
  }
}
```

---

### CancelOrder (Mutation Real - Cancelamento de Pedido)

Cancela um pedido existente.

**Argumentos:**

| Campo     | Tipo  | Obrigatório |
| --------- | ----- | ----------- |
| `orderId` | `ID!` | **Sim**     |

**Mutation Completa:**

```graphql
mutation CancelOrder($orderId: ID!) {
  cancelOrder(orderId: $orderId) {
    message
    __typename
  }
}
```

**Variáveis de Exemplo:**

```json
{
  "orderId": "15927"
}
```

> ⚠️ **Limitação**: A mutation retorna erro "order not is cancelable" quando o pedido já está em processamento (status "AGUARDANDO SEPARAÇÃO" ou posterior). Cancelamento só é possível para pedidos recém-criados que ainda não entraram em separação.

---

## Notas

- **Introspection desabilitada**: Não é possível consultar o schema via `__schema`
- **Autenticação**: Operações de carrinho, pedidos e dados do consumidor requerem JWT no header `Authorization: Bearer <token>`
- **Sessão via Cookie**: O site também usa cookies para manter sessão; para automação, capture o cookie `next-auth.session-token`
- **Rate limiting**: API pode limitar requisições excessivas
- **Backend**: NestJS com Apollo Server Federation
- **Pedido mínimo**: R$ 30,00 para entrega
