# Brasão: pedidos

Operações sobre pedidos já criados. Exigem token.

> Validação de 29/11/2026 (fonte: consulta): `CancelOrder` com `orderId`, enviada sem token, passa pela validação do gateway e
> devolve `UNAUTHENTICATED`; um campo ou argumento inexistente devolveria 400 `invalid query`.
> O argumento `description` e a execução autenticada não foram testados.

## CancelOrder (mutation)

Cancelaria um pedido existente, mas não funciona para o usuário cliente: com o token de cliente, o
pedido não é cancelado (fonte: autor, 29/11/2026). Um pedido criado por `CreateCartOrder` não tem
como ser desfeito pela API.

**Argumentos:**

| Campo         | Tipo     | Obrigatório |
| ------------- | -------- | ----------- |
| `orderId`     | `ID!`    | **Sim**     |
| `description` | `String` | Não         |

`description` é o motivo do cancelamento, digitado pelo usuário na tela "Solicitar cancelamento" do app (rótulo "Motivo", placeholder "Digite o motivo do cancelamento"; chaves `screen.order_history.cancel_order.validation.required` e `.validation.max`). A query `OrderDetails` do app lê `orderCancelable`, `requestCancelReason` e `requestCancelDate` do pedido. Fonte: repositório (bundle do app v3005.1.0), 29/11/2026. Pela API, `description` não foi testado: `CreateCartOrder` não se executa.

Os status `screen.order_history.cancel_order.status.pending` e `screen.order_history.cancel_order.status.canceled` indicam que o app trata a operação como pedido de cancelamento (inferência, coerente com a nota do autor acima).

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
  "orderId": "<order-id>"
}
```

> ⚠️ **Limitação**: A mutation retorna erro "order not is cancelable" quando o pedido já está em processamento (status "AGUARDANDO SEPARAÇÃO" ou posterior). Cancelamento só é possível para pedidos recém-criados que ainda não entraram em separação.

---
