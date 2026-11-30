# Brasão: listas de compras

Listas de compras do consumidor. Só existem no app: o site não tem a tela (só os textos, num arquivo de tradução compartilhado) e URLs como `/avenida/listas` caem na rota de departamento (fonte: repositório, 29/11/2026). Exigem token. O texto das operações está em [operacoes-app.graphql](operacoes-app.graphql), pelo nome do app.

> Validação de 29/11/2026 (fonte: consulta): as 9 operações, com o texto do app e sem token, devolvem `UNAUTHENTICATED` (forma válida), inclusive com `ShoppingListItemInput` `{modelId, checked}`. A coluna "Autenticada" vem de consulta autenticada, na mesma data.

---

## Operações

| Operação (app) | Campo raiz e argumentos | Retorno | Autenticada |
| --- | --- | --- | --- |
| `ShoppingLists` | `shoppingLists` | `id name items{checked modelId}`; também `consumerId createdAt updatedAt` (aceitos pelo gateway sem token; fonte: consulta, 29/11/2026) | sim: devolve as listas do app |
| `ShoppingListDetails` | `shoppingListItems(id: String!, storeId: String!, page: Float!, pageSize: Float!)` | `records`, `items{checked modelId product{...MinProductFragment}}` | sim: produtos com nome, preço e estoque; `priceWithDiscount` vem `0` (não `null`) em alguns sem desconto |
| `CreateShoppingList` | `createShoppingList(name: String!)` | `id name` | sim: a API aceita nome de 3 caracteres. Regra do app: exige 3 ou mais caracteres e recusa nome repetido; repetido não testado |
| `UpdateShoppingList` | `updateShoppingList(id: String!, name: String!)` | `message` | não executada |
| `UpdateShoppingListItems` | `updateShoppingListItems(shoppingListId: String!, items: [ShoppingListItemInput!]!)` | lista completa | sim: só atualiza o `checked` dos itens que já estão na lista; item não enviado fica como está, item novo é ignorado, `items: []` não muda nada; a resposta traz a lista inteira. Para adicionar use `SyncItemToShoppingLists`; para remover, `DeleteShoppingListItems` |
| `SyncItemToShoppingLists` | `syncItemToShoppingLists(modelId: String!, modelIds: [String!], shoppingListIds: [String!]!)` | `success` | sim: `success: "synced"` (string); item aparece desmarcado. Com uma única lista em `shoppingListIds` e sem `modelIds`, o item entra nela e as outras listas mantêm a contagem de itens (fonte: consulta, 29/11/2026); `modelIds` não testado |
| `DeleteShoppingListItems` | `deleteShoppingListItems(shoppingListId: String!, modelIds: [String!])` | `success` | sim: com `shoppingListId` e `modelIds: ["<model-id>"]`, devolve `success: "deleted"` (string); o item sai da lista e os demais ficam (fonte: consulta, 30/11/2026) |
| `DeleteShoppingList` | `deleteShoppingList(id: String!)` | `success` | sim: `success: "deleted"`, a lista some |
| `AddShoppingListToCart` | `addShoppingListToCart(shoppingListId: String!, storeId: String!)` | `success` | não executada: mexe no carrinho real; quantidade por item desconhecida |

---

## Notas

- Os itens são guardados pelo `modelId` do produto, não pelo `id` do carrinho. Exemplo: o sal tem `id` 145842 e `modelId` 135843. Para resolver o `modelId`, veja `ecommerceProduct` em [catalogo.md](catalogo.md#ecommerceproduct).
- `ShoppingListItemInput`: `modelId: String!`, `checked: Boolean!` (fonte: consulta autenticada, 29/11/2026). Sem um dos dois, ou com `checked: null`, a resposta é 400 `missing input value`; tipo errado (número em `modelId`) dá 400 `invalid input value`. Não há outro campo: `quantity` dá `Field "quantity" is not defined by type "ShoppingListItemInput"`.
- Existe `shoppingList(id: ...)`, que o app não usa. Devolve `{ shoppingList { id name items{...} } }` (fonte: consulta autenticada, 29/11/2026).
- O app tem uma família separada de listas do clube: `ClubShoppingList`, `ClubShoppingLists`, `CreateClubShoppingList`, `UpdateClubShoppingList`, `DeleteClubShoppingList` e `AddItemToClubShoppingLists`. Não foi validada; o texto está em [operacoes-app.graphql](operacoes-app.graphql) (fonte: repositório, 29/11/2026).
- Nas operações, `id` e `shoppingListId` recebem o ID da lista (`<shopping-list-id>`).

---
