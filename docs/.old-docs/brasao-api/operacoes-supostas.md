# Operações supostas do Brasão (arquivo)

Parte da primeira versão de `docs/apis/brasao.md`, escrita antes da captura das operações reais
no navegador. Arquivada em 29/11/2026 (fonte: autor) ao dividir a referência em
[docs/apis/brasao/](../../apis/brasao/README.md).

Validação de 29/11/2026 (fonte: consulta): cada operação abaixo foi enviada sem token, com
argumentos de teste e pedindo só `__typename`. Todas devolveram 400 `invalid query`, como um
campo inexistente; uma operação real, nas mesmas condições, devolve `UNAUTHENTICATED`. Sem token,
nenhuma delas executaria. A `cart` existe, mas com `storeId: ID!` e outros campos: veja
[carrinho.md](../../apis/brasao/carrinho.md). A `signIn` do fluxo não foi testada; o login real é
a mutation `login` ([auth.md](../../apis/brasao/auth.md)).

| Operação suposta | Resultado | Operação real equivalente |
| --- | --- | --- |
| `addItemToCart` | `invalid query` | `AddOrUpdateCartItem` |
| `updateCartItem` | `invalid query` | `AddOrUpdateCartItem` (inferência) |
| `removeCartItem` | `invalid query` | não capturada |
| `cart` (com `totals`) | `invalid query` | `Cart` |
| `deliverySlots` | `invalid query` | `CartPickUpSchedule` (inferência) |
| `selectDeliverySlot` | `invalid query` | `SaveCartPickUpSchedule` (inferência) |
| `paymentMethods` | `invalid query` | `AllPaymentMethods` |
| `selectPaymentMethod` | `invalid query` | `SaveCartOfflinePaymentMethod` |
| `addresses` | `invalid query` | não capturada |
| `createOrder` | `invalid query` | `CreateCartOrder` |

Os IDs de pagamento abaixo (`PIX_DELIVERY` e outros) vêm dessa versão; na captura real, o
`paymentMethodId` é numérico (por exemplo, `"24"`).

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
