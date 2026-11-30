# Brasão Supermercados: API GraphQL

Referência da API GraphQL da Mercafacil usada pelo Brasão, dividida por assunto. Cada operação
mora num só arquivo.

| Arquivo | Conteúdo | Token |
| --- | --- | --- |
| [catalogo.md](catalogo.md) | `stores`, `store` (departamentos), `ecommerceProducts`, `ecommerceProduct`, tipos e exemplos cURL | não |
| [conteudo.md](conteudo.md) | encartes, receitas, formulários, páginas, links em destaque e notificações | não |
| [auth.md](auth.md) | `login` | não |
| [carrinho.md](carrinho.md) | `AddOrUpdateCartItem`, `AddOrUpdateCartItemV2` (peso fracionado), `Cart` e `SetCartItemRemarks` | sim |
| [checkout.md](checkout.md) | endereços, entrega, retirada, pagamento, observações, estado do checkout e `CreateCartOrder` | sim |
| [pedidos.md](pedidos.md) | `Orders`, `OrderDetails` e `CancelOrder` (que não cancela com o usuário cliente) | sim |
| [listas.md](listas.md) | listas de compras (só no app): 9 operações | sim |
| [fluxo-compra.md](fluxo-compra.md) | ordem das operações de uma compra | — |
| [operacoes-app.graphql](operacoes-app.graphql) | operações e fragments do app, texto extraído | — |

As operações supostas na primeira exploração da API (`addItemToCart`, `deliverySlots`, `createOrder` e
outras) não existem (fonte: consulta, 29/11/2026).

---

## Endpoint

```
POST https://fed-gateway.mercafacil.com/graphql
```

---

## Headers Obrigatórios

| Header            | Valor              |
| ----------------- | ------------------ |
| `Content-Type`    | `application/json` |
| `x-custom-origin` | `brasao.com.br`    |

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

## Notas

- **Site e app** compartilham o gateway. O site é um app Next.js único da Mercafacil para todos os mercados, com rotas `[lang]/[tenant]/[store]` e 38 operações nos 55 chunks (fonte: repositório, 29/11/2026). O app tem mais operações: [operacoes-app.graphql](operacoes-app.graphql).
- **Introspection desabilitada**: `__schema` devolve `introspection has been disabled` (fonte: consulta, 29/11/2026).
- **Autenticação**: Operações de carrinho, pedidos e dados do consumidor requerem JWT no header `Authorization: Bearer <token>`
- **Sessão via Cookie** (fonte: consulta, 29/11/2026): depois do login, o site guarda a sessão em três cookies httpOnly de `www.brasao.com.br`: `token` (JWT), `refreshToken` e `session_http_only`. Não usa `next-auth.session-token` nem `__MFTOKEN__`, e não guarda token em `localStorage` nem em `sessionStorage`. A automação não precisa dos cookies: use o `accessToken` do `login` ([auth.md](auth.md)).
- **Rate limiting** (não verificado): API pode limitar requisições excessivas
- **Backend** (inferência): NestJS com Apollo Server Federation
- **Pedido mínimo**: veja [checkout.md](checkout.md#configurações-de-entrega).

---
