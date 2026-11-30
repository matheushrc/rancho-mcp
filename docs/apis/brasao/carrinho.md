# Brasão: carrinho

Operações capturadas no navegador durante uma navegação autenticada, e a `AddOrUpdateCartItemV2`,
que vem do texto do app. Exigem token.

> Validação de 29/11/2026 (fonte: consulta): cada operação deste arquivo, exceto
> `AddOrUpdateCartItemV2`, enviada sem token, passa pela validação do gateway e
> devolve `UNAUTHENTICATED`; um campo ou argumento inexistente devolveria 400 `invalid query`.
> A execução autenticada foi refeita só para `AddOrUpdateCartItem` e `Cart`; ver a nota de cada
> operação.
> Os argumentos das operações deste arquivo, exceto `AddOrUpdateCartItemV2`, batem com os do app
> (fonte: repositório, 29/11/2026).

---

## AddOrUpdateCartItem (mutation)

Adiciona ou atualiza um item no carrinho. Esta é a mutation real usada pelo site. O `quantity` é
`Int`: não há como pôr peso fracionado por ela (um produto por kg com `quantity: 1` põe 1 kg).
Para fração, use [`AddOrUpdateCartItemV2`](#addorupdatecartitemv2-mutation) (fonte: consulta
autenticada, 30/11/2026).

> Validação de 29/11/2026 (fonte: consulta autenticada): `quantity` é a quantidade final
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

## AddOrUpdateCartItemV2 (mutation)

Adiciona ou atualiza um item no carrinho, com `quantity` fracionado. É a mutation que o
`add_to_cart` deste repositório usa e a que serve para peso fracionado em produto vendido por kg.
Origem: o texto do app, em [operacoes-app.graphql](operacoes-app.graphql) (mutation
`AddOrUpdateCartItemV2`, que seleciona só `__typename` e `cartItem { __typename id }`; fonte:
repositório, 30/11/2026).

> Validação de 30/11/2026 (fonte: consulta autenticada):
>
> - `quantity` é a quantidade final do item e substitui a atual. `quantity: 0` remove o item: a
>   resposta traz `cartItem: null`, sem erro.
> - Produto vendido por kg (no catálogo, `unitOfMeasurement.abbreviation` `kg`, com
>   `initialWeight` e `incrementalWeight`, por exemplo 0.2 e 0.1): `quantity: 0.3` fica 0.3 no
>   carrinho e é cobrado por kg. Um valor fora do incremento (0.35) também é aceito como está.
> - Produto vendido por unidade: `quantity: 12.5` virou 13 no carrinho.
> - A query `Cart` devolve `quantity` fracionado (0.3) para item por kg.
> - `product.weighable` vem `null` inclusive para produtos por kg: não serve para distinguir.
>   Use `unitOfMeasurement.abbreviation` do catálogo ([catalogo.md](catalogo.md)).

**Input Type:** `AddOrUpdateShowcaseCartItemInput`

| Campo       | Tipo                                                     |
| ----------- | -------------------------------------------------------- |
| `productId` | não lido do schema (aceitou string)                      |
| `quantity`  | número que aceita fração (tipo exato não lido do schema) |
| `storeId`   | não lido do schema (aceitou string)                      |

O input aceitou estes três campos, os mesmos da V1 (fonte: consulta autenticada, 30/11/2026).
Obrigatoriedade e tipos não foram lidos do schema.

**Retorno:** `AddOrUpdateShowcaseCartItemResponse`, com `cartItem` do tipo `ShowcaseCartItem`.

| Seleção em `cartItem` | Resultado |
| --- | --- |
| `id`, `quantity`, `price`, `discount`, `remarks`, `acceptSimilar`, `product { name }`, `product { weighable }` | aceita |
| `product { id }`, `product { modelId }`, `product { unitOfMeasurement { ... } }` | HTTP 400 `invalid query` |

A seleção da V1 (com `product { id modelId ... unitOfMeasurement }`) não serve na V2.

**Mutation de exemplo** (seleção mínima executada em 30/11/2026, a que o `add_to_cart` usa):

```graphql
mutation AddOrUpdateCartItemV2($data: AddOrUpdateShowcaseCartItemInput!) {
  addOrUpdateCartItemV2(data: $data) {
    cartItem {
      id
      quantity
    }
  }
}
```

**Variáveis de Exemplo:**

```json
{
  "data": {
    "productId": "<product-id>",
    "quantity": 0.3,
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

**Preço do item (fonte: consulta com token, 30/11/2026, loja 1, `AddOrUpdateCartItemV2` e resposta do `Cart`):**

- O carrinho aplica promoção e atacado sozinho: o `price` do `CartItem` já é o preço efetivo, e o `discount` do item vem `0` mesmo com promoção ou atacado aplicados.
- Atacado: um refrigerante de 2 L (`price` 7,99, atacado 6,59 a partir de 6) vem a 7,99 com 5 unidades e a 6,59 com 6, com o subtotal recalculado.
- Promoção e atacado no mesmo produto: uma lata de 350 ml (`price` 3,99, `priceWithDiscount` 3,69, atacado 3,07 a partir de 12) vem a 3,69 com 11 unidades e a 3,07 com 12. O atacado substitui a promoção, não soma.
- O mínimo do atacado conta por produto: 6 latas de um produto e 6 de outro, com o mesmo atacado (3,07 a partir de 12), ficaram as duas a 3,69.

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
