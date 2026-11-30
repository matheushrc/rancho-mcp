# Brasão: carrinho

Operações capturadas no navegador durante uma navegação autenticada. Exigem token.

> Validação de 29/11/2026 (fonte: consulta): cada operação deste arquivo, enviada sem token, passa pela validação do gateway e
> devolve `UNAUTHENTICATED`; um campo ou argumento inexistente devolveria 400 `invalid query`.
> A execução autenticada foi refeita só para `AddOrUpdateCartItem` e `Cart`; ver a nota da
> mutation.
> Os argumentos das operações deste arquivo batem com os do app (fonte: repositório, 29/11/2026).

## AddOrUpdateCartItem (mutation)

Adiciona ou atualiza um item no carrinho. Esta é a mutation real usada pelo site.

> Validação de 29/11/2026 (fonte: consulta autenticada, loja 1): `quantity` é a quantidade final
> do item e substitui a atual (item com 1, enviado `quantity: 2`, ficou com 2). `quantity: 0`
> remove o item: a resposta traz `cartItem: null`, sem erro, e o item some de `cartItems`.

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

## Cart (query)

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

## SetCartItemRemarks (mutation)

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
