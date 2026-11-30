# Arquitetura

Servidores MCP, via stdio, que dão a um agente de compras acesso a supermercados. Estado
verificado no código em 29/11/2026 (fonte: repositório).

---

## Servidores

Cada arquivo de `src/servers/` é um servidor `MCPServer` (`mcp` 2.x) independente, executado com
`uv run --directory <raiz do repo> python src/servers/<nome>.py`.

O servidor só cria o `MCPServer`, com o campo `instructions`, e registra a lista de tools dele
(`BRASAO_TOOLS` ou `RANCHO_TOOLS`, de `src/tools/__init__.py`) com `add_tool`. O `instructions`
traz as regras gerais de uso das tools. O texto fica em `src/tools/instructions.py`:
`BRASAO_INSTRUCTIONS` e `RANCHO_INSTRUCTIONS`, com uma base comum; o `rancho` acrescenta o
parâmetro `supermarket` e o uso de `calculate_ratio`.

| Servidor | Arquivo | Papel |
| --- | --- | --- |
| `brasao` | `src/servers/brasao.py` | Só o Brasão: lojas, departamentos, busca, login e carrinho. |
| `rancho` | `src/servers/rancho.py` | Tools com o parâmetro `supermarket`, pronto para mais de um mercado; hoje só o Brasão. |

---

## Suporte por mercado no `rancho`

Cada tool do `rancho` (`src/tools/rancho.py`) roteia por `supermarket` (hoje só `"brasao"`). A
combinação sem implementação chama `not_supported` (`src/tools/base.py`), que levanta
`NotImplementedError`; o SDK devolve a mensagem ao modelo como erro da tool.

| Tool | Brasão |
| --- | --- |
| `search_products` | sim |
| `calculate_ratio` | não depende do mercado |
| `list_stores` | sim |
| `list_departments` | sim |
| `login` | sim |
| `get_cart` | sim |
| `add_to_cart` | sim |
| `set_item_remark` | sim |

Para incluir um mercado, siga a docstring do topo de `src/tools/rancho.py`.

---

## Camadas

| Camada | Pasta | Papel |
| --- | --- | --- |
| Servidores | `src/servers/` | Criam o `MCPServer` e registram as tools. |
| Tools | `src/tools/` | Assinatura e docstring de cada tool (o contrato com o modelo), um módulo por servidor; `base.py` tem o `Supermarket` e o `not_supported`. |
| Repositories | `src/repositories/` | Acesso à API de cada mercado: envio da requisição, erros GraphQL e conversão nos modelos. |
| Queries | `src/queries/` | Texto das operações de cada mercado, uma classe por mercado (`BrasaoQueries`). |
| Modelos | `src/models/` | Modelos Pydantic devolvidos pelas tools. |

As duas pastas de tools usam o mesmo repository: a lógica de cada mercado existe uma vez só.

---

## Integração com cada mercado

- Brasão: API GraphQL da Mercafacil (`fed-gateway.mercafacil.com/graphql`), documentada em
  [apis/brasao/](apis/brasao/README.md). A tool `login` devolve o `access_token`, e as tools de
  carrinho o recebem como parâmetro `token`, enviado como `Authorization: Bearer`.

---

## Modelos

- `src/models/produto.py`: `Produto`, base comum (nome, marca, preço, quantidade, unidade e
  razão), `Razao`, resultado de `calculate_ratio`, e o tipo `UnitTypes`.
- `src/models/brasao.py`: `BrasaoProduct`, `Cart` e `CartItem`.

---
