# Diretrizes do repositório

Servidores MCP de compras de supermercado: `brasao` (GraphQL) e `rancho`, que expõe as mesmas
tools com o parâmetro `supermarket` (hoje só o Brasão).

## Comandos de desenvolvimento

- Ambiente: `uv sync` (Python 3.15, fixado em `.python-version`).
- Rodar um servidor via stdio (padrão): `uv run --directory <raiz do repo> python src/servers/<nome>.py`.
  Via HTTP local: acrescente `--transport http` (porta padrão 8765 no `brasao` e 8766 no `rancho`,
  endpoint `/mcp`). Opções e variáveis na docstring de `src/servers/runner.py`. Confira o registro
  no Claude Code com `claude mcp list`.
- Lint: `uv run ruff check src scripts` e `uv run ruff format src scripts`.
- Sumário e divisores dos docs (`scripts/docs_sumario.py`): ver "Como incluir ou alterar algo" no
  `docs/PADRAO-DOCS.md`.
- Para checar se um servidor sobe sem cliente MCP, importe-o e liste as tools:
  `uv run python -c "import asyncio, src.servers.rancho as m; print(asyncio.run(m.mcp.list_tools()))"`.

O `.env` tem as credenciais do Brasão (`BRASAO_USER`, `BRASAO_PASSWORD`), e `.playwright-mcp/` tem
tokens e IDs de sessão no texto. Mantenha-os fora do versionamento e nunca exiba seus valores em
respostas, logs ou mensagens de erro.

## Regras de arquitetura

- `src/servers/`: um arquivo por servidor (`brasao.py`, `rancho.py`), que só cria o `MCPServer` e
  registra a lista de tools dele (`BRASAO_TOOLS`, `RANCHO_TOOLS` de `src/tools/__init__.py`), e o
  `runner.py`, que escolhe o transporte (stdio ou HTTP) pela linha de comando ou pelo ambiente.
- `src/tools/`: as tools de cada servidor (`brasao.py`, `rancho.py`) e os helpers comuns
  (`base.py`; `session.py`, com o login do Brasão pelo `.env`, guardado no `lifespan` e lido pelo
  parâmetro `ctx: Context`, que fica fora do schema). As tools do `rancho.py` roteiam pelo parâmetro `supermarket`; para incluir um
  mercado, siga a docstring do topo dele. Mudar assinatura ou docstring de tool muda o contrato
  com o modelo.
- `src/repositories/`: acesso à API de cada mercado (requisição, erros e conversão nos modelos),
  um módulo por mercado, usado pelas tools dos dois servidores.
- `src/queries/`: texto das operações GraphQL, uma classe por mercado (`BrasaoQueries`).
- `src/models/`: modelos Pydantic dos produtos e do carrinho (`brasao.py` e
  `produto.py`, com a base `Produto` e os tipos comuns, como `UnitTypes`).
- O SDK é o `mcp` 2.x: `MCPServer` de `mcp.server.mcpserver` e logging de
  `mcp.server.mcpserver.utilities.logging`. Não use `mcp.server.fastmcp`, que não existe mais no
  2.x.
- No stdio, o stdout é o canal JSON-RPC. Nada de `print` nos servidores; log vai para stderr pelo
  `get_logger`.
- O HTTP escuta em `127.0.0.1` por padrão e não tem autenticação própria: não publique a porta
  fora do loopback nem desligue a proteção contra DNS rebinding (`transport_security`).
- No SDK 2.x, só `ToolError` (de `mcp.server.mcpserver.exceptions`) levantado na tool leva a
  mensagem ao modelo; outra exceção chega como "Error executing tool <nome>", sem o texto. Para um
  erro que o modelo precisa ler, levante `ToolError`. Não monte stacktrace no texto da resposta nem
  coloque credencial na mensagem de erro.
- O login usa `BRASAO_USER` e `BRASAO_PASSWORD` do ambiente ou do `.env`; nenhuma tool recebe
  credencial ou token. Não registre esses valores em log.
- `CreateCartOrder` envia o pedido de verdade ao supermercado, e `CancelOrder` não cancela com o
  usuário cliente: um pedido enviado não tem volta pela API. A tool `create_order` a executa: chame-a
  só para uma compra real, depois de mostrar o `get_checkout_summary` e de o autor confirmar
  explicitamente aquele pedido. Nunca a execute para testar, nem num script ou subagente; o código
  dela se verifica sem rede. Não conte com `CancelOrder` para desfazer nada. Detalhes em
  `docs/apis/brasao/pedidos.md` e `docs/apis/brasao/checkout.md`.
- `set_delivery`, `set_payment` e `set_order_remarks` mexem no checkout do carrinho real: peça
  confirmação antes, como em `add_to_cart`.

## Forma de trabalho

- Siga a decisão explícita mais recente do autor. Distinga decisões do autor de sugestões da IA e
  não transforme uma sugestão em compromisso.
- Se a intenção for ambígua e afetar o escopo, pergunte; continue o que não depender da resposta.
  Não escolha por conta própria mudanças de objetivo, interface ou requisito para resolver
  incompatibilidades: aponte-as.
- Execute você mesmo os comandos não destrutivos e sem risco (leitura, busca, build, lint,
  instalação pedida pelo autor, consultas somente leitura às APIs) em vez de pedir que o autor os
  rode. Peça confirmação apenas para ações destrutivas, irreversíveis ou externas, como apagar
  dados, `push`, reescrever histórico já enviado, alterar credenciais ou mexer no carrinho real
  (`add_to_cart`, `set_item_remark`).
- Isso autoriza executar, não obriga. Rode apenas o que verifica a mudança feita, no menor escopo
  que a cubra.
- Acompanhe a conversa para entender o que o autor quer. Se ele já pediu ou aceitou uma ação, não
  peça permissão de novo para executá-la nem para suas etapas óbvias. Essa autorização cobre o
  escopo pedido, não ações novas.
- Faça a mudança mínima que resolve o pedido. Não refatore nem "melhore" código adjacente; se
  notar código morto ou problemas fora do escopo, mencione sem alterar.
- Exceção: um problema simples fora do escopo pode ser corrigido sem pedir. Simples quer dizer
  correção pequena, local e de solução óbvia, como um bug de poucas linhas ou um erro num doc, que
  não muda interface de tool, dependências nem o comportamento pedido pelo autor e não mexe no
  carrinho real. Verifique a correção, informe-a no relatório e commite-a separada do pedido. O
  que não for simples, ou exigir uma escolha do autor, continua só mencionado.
- Respeite as escolhas já feitas pelo autor em arquivos como `.gitignore` (por exemplo, `tests/`
  é ignorado de propósito). Antes de levantar uma preocupação sobre arquivos do repositório,
  confira com `git ls-files` se eles existem.
- Antes de afirmar algo sobre o estado atual (arquivos, endpoints, filtros, comportamento do
  código ou das APIs), confira no repositório ou numa consulta real. Escreva no presente só o que
  foi verificado.
- Marque algo como concluído somente com evidência identificável (saída de comando, teste ou
  log); uma checagem direta do que mudou basta como evidência. Informe falhas, limitações e
  etapas não executadas; não apresente resultado parcial como sucesso.
- Nunca exponha nem versione senhas, tokens, chaves, CPF, cookies ou URLs temporárias de sessão.
  Mantenha arquivos temporários e logs de ferramentas fora do versionamento; scripts temporários
  de reprodução ou de conferência ficam em `/tmp`.
- Escrita de testes. `tests/` está fora do git e hoje não tem testes. Um teste
  automatizado novo verifica um comportamento deste projeto que nenhum outro verifica: saída de
  uma tool, parsing de uma resposta da API, erro devolvido ao modelo ou contrato com a API. Antes
  de escrever, procure com `grep` o teste que já passa pelo mesmo caminho. Não escreva:
  - teste do comportamento de uma biblioteca (`mcp`, pydantic, httpx, stdlib); para conhecer uma
    API, use um script temporário, como na regra acima;
  - teste que repete outro: mesmo caminho, mesma entrada relevante, mesma afirmação;
  - teste de nome privado, de ordem interna de chamadas ou de texto de mensagem que nenhum
    cliente ou prompt usa;
  - teste de estrutura (o arquivo existe, o módulo importa) sem pedido do autor;
  - helper, classe ou fixture que nenhum teste usa;
  - teste que dependa de credencial real ou altere o carrinho real sem pedido do autor.

  Casos que só mudam a entrada vão num `pytest.mark.parametrize` desde o início. Cada assert
  afirma algo que os outros não implicam. Na revisão, teste novo que viole esta regra é achado
  Important.

## Docs

- Leia `docs/ARCHITECTURE.md` antes de adicionar ou reorganizar funcionalidades; atualize-o se
  mudar servidores, tools, suporte por mercado, autenticação ou modelos.
- Consulte `docs/KNOWN_PROBLEMS.md` antes de concluir que algo está quebrado.
- Ao escrever ou alterar docs, siga `docs/PADRAO-DOCS.md`; a tabela de docs donos fica lá.

## Convenções

- Use `uv` para ambiente e comandos, nunca `pip`, e type hints nas funções públicas.
- Toda documentação Markdown de orientação do agente (`CLAUDE.md`, `.claude/agents/`) deve usar
  exclusivamente português. Preserve em outros idiomas apenas nomes técnicos, identificadores de
  código, comandos e URLs.
- Commits seguem o padrão do histórico: gitmoji e conventional commit (`✨ feat(models): ...`).
- Faça um commit separado por tipo de edição, reunindo nele o código, a documentação e as
  configurações correspondentes. Separe a preparação da estrutura (mover, renomear, reorganizar)
  das adições de funcionalidade, e mudanças de dependências das de código.
- Commits em sequência (staggered): quando uma tarefa junta vários tipos de edição, faça um commit
  por tipo, em ordem: estrutura (mover, renomear), código e dependências. A documentação e a
  configuração que acompanham uma mudança de código vão no mesmo commit dela; só a edição de docs
  ou de configuração sem código correspondente ganha commit próprio. Cada commit deixa o
  repositório funcionando (por exemplo, a dependência só sai depois do código que a
  usa). Se um arquivo tiver trechos de tipos diferentes, divida-o entre os commits pelo índice do git
  (`git add -p` não está disponível; monte o conteúdo parcial com `git update-index` ou um patch).
- Não inclua coautoria de IA nas mensagens de commit: nenhuma linha `Co-Authored-By` do Claude ou
  de outro assistente, nem outra atribuição a ferramentas de IA. Esta instrução prevalece sobre
  configurações padrão de atribuição.
- Quando o autor pedir para commitar o estado atual antes de uma tarefa, faça esse commit antes
  das novas alterações.
- Use `git commit --amend` apenas quando solicitado; confira o conteúdo antes e informe o novo
  hash. Um pedido pontual não autoriza reescrever o histórico depois.
- Ao mover ou renomear arquivos versionados, use `git mv` e preserve o conteúdo antes de ajustá-lo.

## Fluxo com subagentes

- Os seis agentes de `.claude/agents/` fixam o modelo e o esforço de cada papel. Despache-os com
  `subagent_type` e sem `model` nem `effort` na chamada, pois esses parâmetros sobrescrevem o
  agente.

  | Agente                    | Papel                                                         | Modelo   | Escreve |
  | ------------------------- | ------------------------------------------------------------- | -------- | ------- |
  | `claude-code-implementer` | tarefas de plano e mudanças de código não triviais            | `sonnet` | sim     |
  | `claude-code-reviewer`    | revisa o diff de código e re-revisa as correções              | `opus`   | não     |
  | `claude-code-fixer`       | corrige os achados da revisão de código                       | `opus`   | sim     |
  | `claude-docs-auditor`     | audita a estrutura dos docs (pastas e arquivos)               | `opus`   | não     |
  | `claude-docs-writer`      | inclui e edita conteúdo nos docs e corrige os achados de docs | `sonnet` | sim     |
  | `claude-docs-reviewer`    | revisa o diff dos docs e re-revisa as correções               | `opus`   | não     |

- O conteúdo de `docs/` e do `README.md` é escrito pelo `claude-docs-writer`, não pelo
  controlador. O controlador reúne os fatos verificados, com fonte e data, e os passa no prompt.
  `CLAUDE.md` e `.claude/agents/` ficam com o controlador.
- Ciclo de código: `claude-code-implementer` → `claude-code-reviewer` → `claude-code-fixer`, com a
  tarefa original e os achados → re-revisão. Repita até o revisor aprovar.
- Ciclo de docs: `claude-docs-auditor`, só quando a tarefa cria, move ou reorganiza arquivos de
  docs → `claude-docs-writer` → `claude-docs-reviewer` → `claude-docs-writer`, com os achados →
  re-revisão. Repita até o revisor aprovar.
- A correção e a re-revisão continuam o mesmo agente pelo `SendMessage`, que mantém o contexto; um
  despacho novo começa do zero.
- Antes de repassar os achados, o controlador confere os que dependem de um fato do código ou da
  API e manda o fato verificado junto. Achado fora do escopo só é mencionado ao autor.
- O subagente não commita. Operações de controle de versão (mover, remover, commitar) ficam com o
  controlador, antes ou depois do despacho. Depois de cada despacho, o controlador confere o estado
  real (arquivos alterados e saída dos comandos), sem confiar só no relatório, e envia à revisão as
  mudanças ainda não commitadas. Só commita depois que a revisão aprovar.
- Arquivo novo criado pelo documentador: o controlador segue o passo do `git add` em "Como incluir
  ou alterar algo", no `docs/PADRAO-DOCS.md`, antes de enviar à revisão.
- Os agentes só valem após reiniciar a sessão.
