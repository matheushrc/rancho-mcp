# Brasão Supermercados: API GraphQL

Referência da API GraphQL da Mercafacil usada pelo Brasão, dividida por assunto. Cada operação
mora num só arquivo.

| Arquivo | Conteúdo | Token |
| --- | --- | --- |
| [catalogo.md](catalogo.md) | `stores`, `store` (departamentos), `ecommerceProducts`, tipos e exemplos cURL | não |
| [conteudo.md](conteudo.md) | encartes, receitas, formulários, páginas, links em destaque e notificações | não |
| [auth.md](auth.md) | `login` | não |
| [carrinho.md](carrinho.md) | `AddOrUpdateCartItem`, `Cart` e `SetCartItemRemarks` | sim |
| [checkout.md](checkout.md) | entrega, retirada, pagamento, observações e `CreateCartOrder` | sim |
| [pedidos.md](pedidos.md) | `CancelOrder`, que não cancela com o usuário cliente | sim |
| [fluxo-compra.md](fluxo-compra.md) | ordem das operações de uma compra | — |

As operações supostas da primeira exploração (`addItemToCart`, `deliverySlots`, `createOrder` e
outras) não existem na API e estão arquivadas em
[.old-docs/brasao-api/operacoes-supostas.md](../../.old-docs/brasao-api/operacoes-supostas.md).

## Endpoint

```
POST https://fed-gateway.mercafacil.com/graphql
```

## Headers Obrigatórios

| Header            | Valor              |
| ----------------- | ------------------ |
| `Content-Type`    | `application/json` |
| `x-custom-origin` | `brasao.com.br`    |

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

## Notas

- **Introspection desabilitada**: `__schema` devolve `introspection has been disabled` (fonte: consulta, 29/11/2026).
- **Autenticação**: Operações de carrinho, pedidos e dados do consumidor requerem JWT no header `Authorization: Bearer <token>`
- **Sessão via Cookie** (não verificado): O site também usa cookies para manter sessão; para automação, capture o cookie `next-auth.session-token`
- **Rate limiting** (não verificado): API pode limitar requisições excessivas
- **Backend** (inferência): NestJS com Apollo Server Federation
- **Pedido mínimo**: veja [checkout.md](checkout.md#configurações-de-entrega).
