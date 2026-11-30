# Brasão: pedidos

Consulta e cancelamento de pedidos já criados. Exigem token.

> Validação de 29/11/2026 (fonte: consulta): `CancelOrder` com `orderId`, enviada sem token, passa pela validação do gateway e
> devolve `UNAUTHENTICATED`; um campo ou argumento inexistente devolveria 400 `invalid query`.
> O argumento `description` e a execução autenticada não foram testados.

---

## Orders (query)

Lista os pedidos do consumidor, inclusive os cancelados (fonte: consulta autenticada, 29/11/2026). Texto da operação do app: `Orders` em [operacoes-app.graphql](operacoes-app.graphql).

**Argumentos:** `orders(page: Int!, pageSize: Int!)`, retorno `page pages results{...}`.

- Os status vistos em `orderStatus` são `DELIVERED` e `CANCELED`.
- Em cada resultado, `orderItems` traz só 2 itens, mesmo quando o pedido tem mais. `quantityItems` é a soma das quantidades, não o número de linhas. Para a lista completa de itens, use `OrderDetails` pedido a pedido.
- O texto do app não pede `product { id }` em `orderItems` (só `product { unitOfMeasurement {...} }`); acrescentado, o campo funciona. `product { id modelId }` devolve HTTP 400 com o erro `invalid query` (fonte: consulta autenticada, 30/11/2026), a mesma resposta que o gateway dá para campo inexistente. Para obter o `modelId` (necessário nas [listas](listas.md)), consulte [`ecommerceProduct(id:)`](catalogo.md#ecommerceproduct) com o `product.id`.

---

## OrderDetails (query)

Devolve um pedido pelo ID, com todos os `orderItems` (fonte: consulta autenticada, 29/11/2026). Texto da operação do app: `OrderDetails` em [operacoes-app.graphql](operacoes-app.graphql).

**Argumentos:** `order(id: ID!)`.

Cada item traz `name`, `quantity` e `product { id }`. Nos itens vendidos por kg o `quantity` vem fracionado (por exemplo, "Alho Solto Nacional Kg" com 0.3 e "Pepino Japonês Kg" com 0.6; fonte: consulta autenticada, 29/11/2026). Esse `product.id` é aceito por [`ecommerceProduct(id:)`](catalogo.md#ecommerceproduct), que devolve o produto com o `modelId` (fonte: consulta autenticada, 29/11/2026). Um produto que saiu do catálogo não resolve em `ecommerceProduct` (ver [catalogo.md](catalogo.md#ecommerceproduct)).

---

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

> **Erro** (inferência; fonte: repositório (histórico do git), primeira exploração da API, 29/11/2026): a mutation pode devolver "order not is cancelable".

---
