# Brasão: checkout

Tipo de entrega, horário de retirada, pagamento, observações e criação do pedido. Operações
capturadas no navegador durante uma navegação autenticada. Exigem token. `CreateCartOrder` cria
um pedido real.

> Validação de 29/11/2026 (fonte: consulta): cada operação deste arquivo, enviada sem token, passa pela validação do gateway e
> devolve `UNAUTHENTICATED`; um campo ou argumento inexistente devolveria 400 `invalid query`.
> A execução autenticada não foi refeita.
> Os argumentos das operações deste arquivo batem com os do app (fonte: repositório, 29/11/2026).

---

## SaveCartDeliveryType (mutation)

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

## SaveCartPickUpSchedule (mutation)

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

## SaveCartOfflinePaymentMethod (mutation)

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

> Os IDs de pagamento estão na tabela de [AllPaymentMethods](#allpaymentmethods-query).

---

## CartPickUpSchedule (query)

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

## AllPaymentMethods (query)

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

**IDs de pagamento** (`4`, `9` e `23`: fonte: consulta autenticada, loja 1, 29/11/2026):

| ID | Nome devolvido | Tipo |
| --- | --- | --- |
| `4` | `credit_card` | online (`cartOnlinePaymentMethods`) |
| `9` | Cartão De Débito | offline (`cartOfflinePaymentMethods`) |
| `23` | PIX na entrega | offline |
| `24` | PIX na retirada | offline (fonte: repositório, histórico do git, 29/11/2026; não veio na consulta da loja 1) |

Inferência: os IDs e a lista offline dependem da loja e do tipo de entrega do carrinho; a fonte de verdade é o `AllPaymentMethods`.

---

## CartDeliveryTypes (query)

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

## SaveCartRemarks (mutation)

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

## CreateCartOrder (mutation)

Cria o pedido a partir do carrinho. Esta é a mutation que finaliza a compra.

> Envia o pedido de verdade ao supermercado, e o usuário cliente não consegue cancelá-lo pela API:
> veja [pedidos.md](pedidos.md#cancelorder-mutation). A mutation abaixo já foi executada com token e
> funciona (fonte: autor, 29/11/2026); não precisa ser testada de novo.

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

## Configurações de Entrega

| Parâmetro      | Valor    |
| -------------- | -------- |
| Pedido mínimo  | R$ 30,00 |
| Frete Normal   | R$ 12,00 |
| Frete Expresso | R$ 18,00 |

> Valores observados na exploração de 05/02/2026, não reconfirmados; podem variar por loja
> e endereço.

---
