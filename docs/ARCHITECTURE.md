# Arquitetura

Servidores MCP, em stdio ou streamable HTTP, que dão a um agente de compras acesso a
supermercados. Estado verificado no código em 30/11/2026 (fonte: repositório).

---

## Servidores

Cada arquivo de `src/servers/` é um servidor `MCPServer` (`mcp` 2.x) independente, executado com
`uv run --directory <raiz do repo> python src/servers/<nome>.py [opções]`.

O servidor cria o `MCPServer`, com o campo `instructions` e o `lifespan` da sessão do Brasão (ver
"Autenticação"), registra a lista de tools dele (`BRASAO_TOOLS` ou `RANCHO_TOOLS`, de
`src/tools/__init__.py`) com `add_tool` e entrega a partida a `src/servers/runner.py`. O `instructions`
traz as regras gerais de uso das tools. O texto fica em `src/tools/instructions.py`:
`BRASAO_INSTRUCTIONS` e `RANCHO_INSTRUCTIONS`, com uma base comum e as regras próprias do `rancho`.

| Servidor | Arquivo | Papel |
| --- | --- | --- |
| `brasao` | `src/servers/brasao.py` | Só o Brasão: lojas, departamentos, busca, carrinho, pedidos e listas de compras. |
| `rancho` | `src/servers/rancho.py` | Tools com o parâmetro `supermarket`, pronto para mais de um mercado; hoje só o Brasão. |

---

## Tools e suporte por mercado

O `brasao` tem 13 tools e o `rancho` tem 14: as mesmas, mais `calculate_ratio`. Nas tools do
`rancho` (`src/tools/rancho.py`), o parâmetro `supermarket` (hoje só `"brasao"`) escolhe o mercado;
a `calculate_ratio` não o recebe, porque não depende do mercado. A combinação sem implementação
chama `not_supported` (`src/tools/base.py`), que levanta `ToolError` (ver "Erros").

| Grupo | Tool | Brasão |
| --- | --- | --- |
| Catálogo | `list_stores` | sim |
| Catálogo | `search_products` | sim |
| Catálogo | `list_departments` | sim |
| Catálogo | `calculate_ratio` (só no `rancho`) | não depende do mercado |
| Carrinho | `get_cart` | sim |
| Carrinho | `add_to_cart` | sim |
| Carrinho | `set_item_remark` | sim |
| Pedidos | `list_orders` (resumo paginado dos pedidos, sem itens) | sim |
| Pedidos | `get_order` (todos os itens de um pedido) | sim |
| Listas de compras | `list_shopping_lists` | sim |
| Listas de compras | `get_shopping_list` (itens com produto e link, numa loja) | sim |
| Listas de compras | `create_shopping_list` | sim |
| Listas de compras | `add_to_shopping_list` (pelo `model_id`) | sim |
| Listas de compras | `remove_from_shopping_list` | sim |

`add_to_cart`, `set_item_remark` e as três tools que alteram listas (`create_shopping_list`,
`add_to_shopping_list` e `remove_from_shopping_list`) mexem nos dados reais da conta: as
`instructions` pedem confirmação do usuário antes de chamá-las. Não há tool que envie o pedido.
Os detalhes da API estão em [apis/brasao/pedidos.md](apis/brasao/pedidos.md) e
[apis/brasao/listas.md](apis/brasao/listas.md).

Para incluir um mercado, siga a docstring do topo de `src/tools/rancho.py`.

---

## Transporte

Os dois servidores sobem em stdio (padrão, sem argumento) ou em streamable HTTP. A lógica fica em
`src/servers/runner.py`, com o uso na docstring dele (fonte: repositório, 30/11/2026).

| Argumento | Variável | Padrão |
| --- | --- | --- |
| `--transport {stdio,http}` | `MCP_TRANSPORT` | `stdio` |
| `--host` | `MCP_HOST` | `127.0.0.1` |
| `--port` | `BRASAO_MCP_PORT` (`brasao`) ou `RANCHO_MCP_PORT` (`rancho`) | 8765 (`brasao`) e 8766 (`rancho`) |

O argumento vence a variável. O endpoint HTTP é `http://<host>:<porta>/mcp`.

A proteção do SDK contra DNS rebinding fica sempre ligada, inclusive com host `0.0.0.0`: só
aceita `Host` `127.0.0.1:*`, `localhost:*` e `[::1]:*`, e `Origin` equivalente. O HTTP não tem
autenticação própria; a porta não deve ser publicada fora do loopback.

---

## Autenticação

- O servidor lê `BRASAO_CPF` e `BRASAO_PASS` do ambiente ou do `.env` na raiz (o ambiente vence),
  só quando uma tool precisa. Credencial ausente vira um erro que cita só os nomes das variáveis.
- Faz o login e guarda o token numa sessão (`BrasaoSession`, em `src/tools/session.py`), criada no
  `lifespan` do `MCPServer`. As tools autenticadas leem a sessão por um parâmetro `ctx: Context`,
  que fica fora do schema da tool.
- O token é renovado quando faltam menos de 300 s para o `exp`, e o login é refeito uma vez se a
  API recusar o token. A validade do token e a ausência de refresh estão em
  [apis/brasao/auth.md](apis/brasao/auth.md).
- Depois de um login recusado por credencial, o servidor espera 60 s antes de tentar de novo.
- Não há tool `login`, e as tools de carrinho, pedidos e listas não têm parâmetro `token`.

---

## Erros

No SDK `mcp` 2.3.0, só `ToolError` (e `ResourceError`) levantado pela tool leva o texto ao
modelo; outra exceção chega só como "Error executing tool <nome>". A sessão converte em
`ToolError` as falhas esperadas de login, de GraphQL e de HTTP; na falha HTTP, a mensagem traz só
o nome da exceção, sem URL nem corpo. O `not_supported` levanta `ToolError` com a operação e o
mercado pedidos, e o texto chega ao modelo. `get_cart` devolve erro, e não carrinho vazio, quando
a API responde com erro.

---

## Camadas

| Camada | Pasta | Papel |
| --- | --- | --- |
| Servidores | `src/servers/` | Criam o `MCPServer`, registram as tools e escolhem o transporte (`runner.py`). |
| Tools | `src/tools/` | Assinatura e docstring de cada tool (o contrato com o modelo), um módulo por servidor; `base.py` tem o `Supermarket` e o `not_supported`; `session.py` tem a sessão do Brasão. |
| Repositories | `src/repositories/` | Acesso à API de cada mercado: envio da requisição, erros GraphQL e conversão nos modelos. |
| Queries | `src/queries/` | Texto das operações de cada mercado, uma classe por mercado (`BrasaoQueries`). |
| Modelos | `src/models/` | Modelos Pydantic devolvidos pelas tools. |

As duas pastas de tools usam o mesmo repository: a lógica de cada mercado existe uma vez só.

---

## Integração com cada mercado

- Brasão: API GraphQL da Mercafacil (`fed-gateway.mercafacil.com/graphql`), documentada em
  [apis/brasao/](apis/brasao/README.md). As operações autenticadas enviam o token da sessão (ver
  "Autenticação") como `Authorization: Bearer`.

---

## Modelos

- `src/models/produto.py`: `Produto`, base comum (nome, marca, preço, quantidade, unidade e
  razão), `Razao`, resultado de `calculate_ratio`, e o tipo `UnitTypes`.
- `src/models/brasao.py`: `BrasaoProduct`, `Cart` e `CartItem`; pedidos (`OrderSummary`,
  `OrderPage`, `OrderItem` e `OrderDetail`); listas (`ShoppingList`, `ShoppingListItem` e
  `ShoppingListPage`).

---
