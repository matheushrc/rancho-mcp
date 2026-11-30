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

`description` é enviado pelo app (fonte: repositório, 29/11/2026; não testado). Inferência: é o motivo do cancelamento.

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
