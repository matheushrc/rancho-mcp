# Arquitetura

Servidores MCP, via stdio, que dão a um agente de compras acesso a supermercados. Estado
verificado no código em 29/11/2026 (fonte: repositório).

---

## Servidores

Cada arquivo de `src/servers/` é um servidor `MCPServer` (`mcp` 2.x) independente, executado com
`uv run --directory <raiz do repo> python src/servers/<nome>.py`.

| Servidor | Arquivo | Papel |
| --- | --- | --- |
| `brasao` | `src/servers/brasao.py` | Só o Brasão: lojas, departamentos, busca, login e carrinho. |
| `rancho` | `src/servers/rancho.py` | Tools com o parâmetro `supermarket`, pronto para mais de um mercado; hoje só o Brasão. |

---

## Suporte por mercado no `rancho`

Cada tool do `rancho` roteia por `supermarket` (hoje só `"brasao"`). A combinação sem
implementação chama `_not_supported`, que levanta `NotImplementedError`; o SDK devolve a
mensagem ao modelo como erro da tool.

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

Para incluir um mercado, siga a docstring do topo de `src/servers/rancho.py`.

---

## Integração com cada mercado

- Brasão: API GraphQL da Mercafacil (`fed-gateway.mercafacil.com/graphql`), documentada em
  [apis/brasao/](apis/brasao/README.md). A tool `login` devolve o `access_token`, e as tools de
  carrinho o recebem como parâmetro `token`, enviado como `Authorization: Bearer`.

---

## Modelos

- `src/models/produto.py`: `Produto`, base comum (nome, marca, preço, quantidade, unidade e
  razão), e o tipo `UnitTypes`.
- `src/models/brasao.py`: `BrasaoProduct`, `Cart` e `CartItem`.

---
