# Brasão: checkout

Endereços, tipo de entrega, agenda de entrega e de retirada, pagamento, observações, estado do
checkout no carrinho e criação do pedido. Operações capturadas no navegador durante uma navegação
autenticada. Exigem token. `CreateCartOrder` cria um pedido real. A ordem das chamadas está em
[fluxo-compra.md](fluxo-compra.md).

> Validação de 29/11/2026 (fonte: consulta): `SaveCartDeliveryType`, `SaveCartPickUpSchedule`,
> `SaveCartOfflinePaymentMethod`, `CartPickUpSchedule`, `AllPaymentMethods`, `CartDeliveryTypes`,
> `SaveCartRemarks` e `CreateCartOrder`, enviadas sem token, passam pela validação do gateway e
> devolvem `UNAUTHENTICATED`; um campo ou argumento inexistente devolveria 400 `invalid query`.
> Execução autenticada de 30/11/2026, loja 1 (fonte: consulta): cada seção diz se a operação foi
> executada com token. `SaveCartPickUpSchedule` e `SaveCartRemarks` não foram; `CartPickUpSchedule` foi
> executada e recusada (ver a seção dela).
> Os argumentos das operações deste arquivo batem com os do app (fonte: repositório, 29/11/2026 e
> 30/11/2026).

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
  "deliveryType": "DELIVERY",
  "storeId": "1",
  "addressId": "<address-id>"
}
```

Com `DELIVERY` e `addressId`, devolve `{availableRegions: [], message: "success"}` (fonte:
consulta autenticada, loja 1, 30/11/2026). Com `PICK_UP` o `addressId` é opcional; a retirada não
foi executada com token.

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
  "receiverName": "<nome>"
}
```

Não foi executada com token (fonte: consulta, 30/11/2026). O `timeRangeId` vem da
[`CartPickUpSchedule`](#cartpickupschedule-query). Na entrega, o equivalente é a
[`SaveCartDeliverySchedule`](#savecartdeliveryschedule-mutation).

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
  "paymentMethodId": "38",
  "changeFor": 0
}
```

Com `paymentMethodId` `"38"` e `changeFor` 0, devolve `message: "success"`. Depois, o
[`CartV2`](#cartv2-query) traz `paymentType: "UPON_DELIVERY"` e `uponDeliveryPaymentMethod: "Cartão Crédito -
Mastercard"` (fonte: consulta autenticada, loja 1, 30/11/2026).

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

É a agenda da retirada; a da entrega é a [`DeliverySchedule`](#deliveryschedule-query).

Executada com token, loja 1, com o carrinho em `DELIVERY` e endereço gravado, e também com o
carrinho vazio, ela é recusada com a mensagem "É obrigatório passar o endereco_id ou
endereco_clube_id" (fonte: consulta, 30/11/2026). Que ela devolva a agenda depois de
`SaveCartDeliveryType` com `PICK_UP` não foi verificado (inferência).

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

**IDs de pagamento** (fonte: consulta autenticada, loja 1, 30/11/2026; `acceptChange` é `false` em todos
os offline; `savedCards` vem vazio no online):

| ID | Nome devolvido | Tipo |
| --- | --- | --- |
| `4` | `credit_card` | online (`cartOnlinePaymentMethods`), sem cartões salvos |
| `21` | Boleto | offline (`cartOfflinePaymentMethods`) |
| `44` | Cartão Crédito - American Express | offline |
| `32` | Cartão Crédito - Cabal | offline |
| `41` | Cartão Crédito - Diners | offline |
| `35` | Cartão Crédito - ELO | offline |
| `38` | Cartão Crédito - Mastercard | offline |
| `9` | Cartão De Débito | offline |
| `27` | Cartão de Crédito - Visa | offline |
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

Com a loja 1 e um `addressId` de entrega, devolve (fonte: consulta autenticada, 30/11/2026):

```json
[
  { "deliveryType": "PICK_UP", "minPrice": 30, "deliversAddress": null },
  { "deliveryType": "DELIVERY", "minPrice": 30, "deliversAddress": true }
]
```

---

## Addresses (query)

Lista os endereços da conta. O campo `main` marca o principal. O `id` de cada endereço é o
`addressId` das operações de entrega e o `receiptAddress` do [`CreateCartOrder`](#createcartorder-mutation).
No app a operação se chama `Addresses` e o alias de `me` é `address_list` (texto em
[operacoes-app.graphql](operacoes-app.graphql); fonte: repositório, 30/11/2026). A consulta
autenticada de 30/11/2026 confirmou que devolve os endereços, com `main` no principal.

**Query Completa:**

```graphql
query Addresses {
  address_list: me {
    id
    addresses {
      id
      postalCode
      street
      neighborhood
      number
      complement
      type
      city {
        id
        name
        state {
          federativeUnit
        }
      }
      coordinates {
        lat
        lng
      }
      main
    }
  }
}
```

`CreateAddress`, `UpdateConsumerAddress` e `DeleteConsumerAddress` existem no app (texto em
[operacoes-app.graphql](operacoes-app.graphql)) e não foram executadas (fonte: consulta, 30/11/2026).
A troca do endereço de entrega está em [fluxo-compra.md](fluxo-compra.md).

---

## DeliverySchedule (query)

Obtém a agenda da entrega para um endereço: as modalidades de entrega com preço, pedido mínimo e as
datas com faixas de horário.

**Argumentos:**

| Campo       | Tipo  | Obrigatório |
| ----------- | ----- | ----------- |
| `storeId`   | `ID!` | **Sim**     |
| `addressId` | `ID!` | **Sim**     |

**Query Completa:**

```graphql
query DeliverySchedule($storeId: ID!, $addressId: ID!) {
  cartDeliverySchedule(storeId: $storeId, addressId: $addressId) {
    deliveries {
      id
      name
      deliveryPrice
      minOrderPrice
      description
      warningMessage
      pickupOnlyProductsAllowed
      scheduleDates {
        date
        scheduleTimeRanges {
          id
          fromTime
          toTime
          price
          disabled
        }
      }
    }
    pickupOnlyProducts {
      product {
        id
        name
      }
    }
  }
}
```

**Variáveis de Exemplo:**

```json
{
  "storeId": "1",
  "addressId": "<address-id>"
}
```

Resposta (fonte: consulta autenticada, loja 1, 30/11/2026): uma entrega com `id` `"2"`, `name`
`"Normal"`, `deliveryPrice` 12 e `minOrderPrice` 30. As datas começam no dia corrente. No dia
corrente as faixas são `46` (10:00 a 12:00), `47` (13:00 a 16:00) e `2` (16:01 a 18:30); nos dias
seguintes há faixas como 09:00 a 12:00.

> Divergência (fonte: consulta autenticada, 30/11/2026): a faixa `46` aparece como 10:00 a 12:00 na
> `DeliverySchedule`, mas o carrinho (`initialScheduledTime` e `finalScheduledTime` do
> [`CartV2`](#cartv2-query)) e o pedido criado gravam 09:00 a 12:00.

---

## SaveCartDeliverySchedule (mutation)

Salva a modalidade e a faixa de horário da entrega no carrinho.

**Argumentos:**

| Campo                    | Tipo      | Obrigatório |
| ------------------------ | --------- | ----------- |
| `addressId`              | `ID!`     | **Sim**     |
| `storeId`                | `ID!`     | **Sim**     |
| `deliveryScheduleItemId` | `ID!`     | **Sim**     |
| `timeRangeId`            | `ID!`     | **Sim**     |
| `receiverName`           | `String`  | Não         |

`deliveryScheduleItemId` é o `id` da entrega em `DeliverySchedule` (`deliveries.id`) e
`timeRangeId` é o `id` da faixa (`scheduleTimeRanges.id`).

**Mutation Completa:**

```graphql
mutation SaveCartDeliverySchedule(
  $addressId: ID!
  $storeId: ID!
  $deliveryScheduleItemId: ID!
  $timeRangeId: ID!
  $receiverName: String
) {
  saveCartDeliverySchedule(
    addressId: $addressId
    storeId: $storeId
    deliveryScheduleItemId: $deliveryScheduleItemId
    timeRangeId: $timeRangeId
    receiverName: $receiverName
  ) {
    message
  }
}
```

**Variáveis de Exemplo:**

```json
{
  "addressId": "<address-id>",
  "storeId": "1",
  "deliveryScheduleItemId": "2",
  "timeRangeId": "46"
}
```

Devolve `message: "success"` (fonte: consulta autenticada, loja 1, 30/11/2026).

---

## CartV2 (query)

Devolve o carrinho com o estado do checkout. O texto completo da operação do app está em
[operacoes-app.graphql](operacoes-app.graphql); a [`Cart`](carrinho.md#cart-query) trata dos itens.

**Argumentos:** `cartV2(storeId: ID!)`.

Campos do checkout (fonte: consulta autenticada, loja 1, 30/11/2026):

| Campo | Conteúdo |
| --- | --- |
| `deliveryType` | tipo de entrega salvo |
| `paymentType` | tipo de pagamento salvo (`UPON_DELIVERY` com pagamento offline) |
| `uponDeliveryPaymentMethod` | nome do método offline salvo |
| `changeFor` | troco salvo |
| `scheduledDate`, `initialScheduledTime`, `finalScheduledTime` | data e faixa agendadas |
| `deliveryScheduledTimeId`, `pickUpScheduledTimeId` | `id` da faixa salva, de entrega ou de retirada |
| `receiverName`, `remarks` | quem recebe e a observação do pedido |
| `quantityOfItems`, `cartTotalValue` | quantidade de itens e total dos itens |
| `shippingCost`, `checkOutTotalValueWithShipping` | frete e total com frete |
| `deliveryAddress` | endereço de entrega (`id`, `street`, `number`, `neighborhood`, `postalCode`, `complement`, `cityId`, `addressType`) |

---

## SaveCartRemarks (mutation)

Salva a observação do pedido inteiro, destinada ao mercado. A observação de cada item é outra
operação: [`SetCartItemRemarks`](carrinho.md#setcartitemremarks-mutation). Não foi executada com
token (fonte: consulta, 30/11/2026).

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

> Envia um pedido real ao supermercado, e o usuário cliente não consegue cancelá-lo pela API:
> veja [pedidos.md](pedidos.md#cancelorder-mutation). A mutation abaixo já foi executada com token e
> funciona (fonte: autor e consulta, 30/11/2026).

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

**Variáveis de Exemplo (pagamento na entrega, já salvo no carrinho):**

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

- `sessionId` é um UUID v4 aleatório gerado pelo cliente.
- `receiptAddress` é o `id` do endereço de entrega ([`Addresses`](#addresses-query)).
- `receiptDocumentNo` é o CPF formatado `000.000.000-00` (CPF na nota).
- `card`, `installments` e `tokenizedCard` são nulos; `paymentReservation` e `alternativeLabel` são `false`.

Com o pagamento na entrega já salvo no carrinho, devolve `{orderId: "<order-id>", message:
"success"}` e `redirectUrl` vazio. Depois da chamada, o carrinho fica vazio e o pedido aparece em
[`OrderDetails`](pedidos.md#orderdetails-query) com status `AWAITING_SEPARATION`, o total com frete
e a faixa agendada (fonte: autor e consulta, 30/11/2026).

> ⚠️ **ATENÇÃO**: Esta mutation cria um pedido real, que não se cancela pela API. Use com cuidado.

---

## Configurações de Entrega

| Parâmetro      | Valor    |
| -------------- | -------- |
| Pedido mínimo  | R$ 30,00 |
| Frete Normal   | R$ 12,00 |
| Frete Expresso | R$ 18,00 |

> Valores observados na exploração de 05/02/2026; o pedido mínimo de 30 e o frete Normal de 12
> foram reconfirmados na loja 1 em 30/11/2026 (fonte: consulta autenticada, em `CartDeliveryTypes` e
> `DeliverySchedule`). O frete Expresso não foi reconfirmado. Podem variar por loja e endereço.

---
