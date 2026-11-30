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
| `brasao` | `src/servers/brasao.py` | Só o Brasão: departamentos, busca, carrinho, pedidos, listas de compras e checkout (com o envio do pedido). |
| `rancho` | `src/servers/rancho.py` | Tools com o parâmetro `supermarket`, pronto para mais de um mercado; hoje só o Brasão. |

---

## Tools e suporte por mercado

O `brasao` tem 20 tools e o `rancho` tem 21: as mesmas, mais `calculate_ratio`. Nas tools do
`rancho` (`src/tools/rancho.py`), o parâmetro `supermarket` (hoje só `"brasao"`) escolhe o mercado;
a `calculate_ratio` não o recebe, porque não depende do mercado. A combinação sem implementação
chama `not_supported` (`src/tools/base.py`; ver "Erros").

| Grupo | Tool | Brasão |
| --- | --- | --- |
| Catálogo | `search_products` | sim |
| Catálogo | `list_departments` | sim |
| Catálogo | `calculate_ratio` (só no `rancho`) | não depende do mercado |
| Carrinho | `get_cart` | sim |
| Carrinho | `add_to_cart` | sim |
| Carrinho | `set_item_remark` | sim |
| Pedidos | `list_orders` (resumo paginado dos pedidos, sem itens) | sim |
| Pedidos | `get_order` (todos os itens de um pedido) | sim |
| Listas de compras | `list_shopping_lists` | sim |
| Listas de compras | `get_shopping_list` (itens com produto e link, na loja configurada) | sim |
| Listas de compras | `create_shopping_list` | sim |
| Listas de compras | `add_to_shopping_list` (pelo `model_id`) | sim |
| Listas de compras | `remove_from_shopping_list` | sim |
| Checkout | `list_addresses` (endereços da conta, sem coordenadas) | sim |
| Checkout | `get_delivery_options` (tipos de entrega, datas e faixas de entrega e de retirada) | sim |
| Checkout | `set_delivery` (grava no carrinho entrega ou retirada, faixa e recebedor) | sim |
| Checkout | `list_payment_methods` (métodos offline e online; dos cartões salvos só a contagem) | sim |
| Checkout | `set_payment` (grava um método offline) | sim |
| Checkout | `set_order_remarks` (observação do pedido inteiro) | sim |
| Checkout | `get_checkout_summary` (o que `create_order` enviaria) | sim |
| Checkout | `create_order` (envia o pedido real) | sim |

A loja que todas as tools usam vem de `BRASAO_STORE_ID` (ambiente ou `.env`, o ambiente vence),
lida por `brasao_store_id()` em `src/tools/session.py`; o padrão é `"1"` (Brasão Avenida, a única
loja que entrega hoje e cujo estoque vale; fonte: autor, 30/11/2026). Nenhuma tool recebe
`store_id`. A tool `list_stores` está desativada (comentada em `src/tools/brasao.py` e
`src/tools/rancho.py`) e não está nas listas de tools.

`add_to_cart`, `set_item_remark`, as três tools que alteram listas (`create_shopping_list`,
`add_to_shopping_list` e `remove_from_shopping_list`) e as de checkout que gravam no carrinho
(`set_delivery`, `set_payment` e `set_order_remarks`) mexem nos dados reais da conta: as
`instructions` pedem confirmação do usuário antes de chamá-las. Os detalhes da API estão em
[apis/brasao/pedidos.md](apis/brasao/pedidos.md), [apis/brasao/listas.md](apis/brasao/listas.md),
[apis/brasao/checkout.md](apis/brasao/checkout.md) e, para a ordem das chamadas,
[apis/brasao/fluxo-compra.md](apis/brasao/fluxo-compra.md).

O checkout só cobre pagamento na entrega ou na retirada: `set_payment` aceita só métodos offline,
e o pagamento online não é suportado. Comportamento das tools de checkout (fonte: repositório,
30/11/2026):

- `create_order` envia o pedido real (`CreateCartOrder`) e não tem volta pela API. As
  `instructions` e a docstring mandam chamá-la só com confirmação explícita do usuário, depois do
  `get_checkout_summary`, e nunca para testar.
- `create_order` exige `expected_total` igual ao `total_with_shipping` do carrinho, com tolerância
  de 1 centavo. Recusa carrinho vazio e carrinho sem tipo de entrega, horário ou pagamento na
  entrega, e entrega sem endereço. Faz uma única requisição, sem repetir: se a resposta se perde, a mensagem manda
  conferir `list_orders` antes de tentar de novo.
- O CPF no comprovante é opcional (`include_cpf_on_receipt`, falso por padrão) e vem de
  `BRASAO_USER`; não vai a log nem a mensagem de erro.
- `set_delivery` na retirada, sem `time_range_id`, grava só o tipo e devolve as faixas;
  `get_delivery_options` avisa em `pickup_note` quando não consegue ler as faixas. Esse ramo não
  foi validado com token (inferência); o comportamento da API de agenda de retirada está em
  [apis/brasao/checkout.md](apis/brasao/checkout.md#cartpickupschedule-query). Na entrega, o
  `time_range_id` é obrigatório.
- `search_products`: `min_price` e `max_price` (inclusivos) valem sobre o `effective_price`
  (ver "Modelos") e são aplicados localmente, depois da paginação, porque o filtro `price` da API
  usa o preço cheio e ignora limites decimais ou zero (ver
  [apis/brasao/catalogo.md](apis/brasao/catalogo.md#ecommerceproducts)). A API recebe só o piso
  `floor(min_price)`, quando for 1 ou mais, com teto `API_PRICE_CEILING` (1.000.000, em
  `src/repositories/brasao.py`), pois exige os dois limites. Como a API filtra pelo preço cheio e
  só recebe o piso arredondado, chegam itens fora da faixa que saem localmente, então qualquer
  limite pode deixar a página com menos itens que `page_size`. Fonte: repositório, 30/11/2026.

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

- O servidor lê `BRASAO_USER` (o CPF do login) e `BRASAO_PASSWORD` do ambiente ou do `.env` na raiz
  (o ambiente vence), só quando uma tool precisa. Credencial ausente vira um erro que cita só os
  nomes das variáveis.
- Faz o login e guarda o token numa sessão (`BrasaoSession`, em `src/tools/session.py`), criada no
  `lifespan` do `MCPServer`. As tools autenticadas leem a sessão por um parâmetro `ctx: Context`,
  que fica fora do schema da tool.
- O token é renovado quando faltam menos de 300 s para o `exp`, e o login é refeito uma vez se a
  API recusar o token. A validade do token e a ausência de refresh estão em
  [apis/brasao/auth.md](apis/brasao/auth.md).
- Depois de um login recusado por credencial, o servidor espera 60 s antes de tentar de novo.
- Não há tool `login`, e as tools de carrinho, pedidos, listas e checkout não têm parâmetro `token`.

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
- `src/models/brasao.py`: `BrasaoProduct`, `WholesalePrice`, `ClubSale`, `Cart` e `CartItem`;
  pedidos (`OrderSummary`, `OrderPage`, `OrderItem` e `OrderDetail`); listas (`ShoppingList`,
  `ShoppingListItem` e `ShoppingListPage`); checkout (`Address`, `TimeRange`, `ScheduleDay`,
  `DeliveryType`, `DeliveryOption`, `DeliveryOptions`, `PaymentMethod`, `PaymentMethods`,
  `CheckoutSummary` e `OrderCreated`).
- `BrasaoProduct` traz `price` (preço cheio), `price_with_discount` e `discount` (só preenchidos
  com desconto real, senão `null`) e `effective_price`: `price_with_discount` quando menor que
  `price`, senão `price`; ignora atacado e clube. `wholesale` é a lista de `WholesalePrice`
  (`price`, `min_quantity`), `[]` sem atacado. `club_sale` é um `ClubSale` ou `null`. A busca
  (`SEARCH_PRODUCTS`) e `SHOPPING_LIST_DETAILS` pedem `wholesale` e `clubSale`; o significado dos
  campos da API está em [apis/brasao/catalogo.md](apis/brasao/catalogo.md#tipos). Fonte:
  repositório, 30/11/2026.

---
