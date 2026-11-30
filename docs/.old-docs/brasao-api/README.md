# Exploração da API do Brasão (arquivo)

Registro congelado da exploração da API GraphQL do Brasão feita em 05/02/2026, antes do servidor
`src/servers/brasao.py`. Era um projeto `uv` separado, sem commits, arquivado aqui em 29/11/2026
(fonte: autor). A referência viva da API é [docs/apis/brasao/](../../apis/brasao/README.md).

Tokens, CPF, senha e IDs de pedido foram trocados por placeholders (`<jwt>`, `<CPF>`, `<senha>`,
`<order-id>`).

- `captured_requests.json`: operações do carrinho (`AddOrUpdateCartItem`, `Cart`) capturadas no
  navegador, com os headers exigidos.
- `graphql_captured.json`: operações públicas e de login capturadas na navegação do site.
- `cancel_payload.json`: payload da mutation `CancelOrder`.
- `operacoes-supostas.md`: operações supostas da primeira versão da referência, que não existem na
  API (validação de 29/11/2026).
- `execute_signin.py`: script de teste da mutation `login` (usa `requests`, fora das dependências).
