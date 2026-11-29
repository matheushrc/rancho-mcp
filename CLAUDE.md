# Diretrizes do repositório

Servidores MCP de compras de supermercado: `celeiro` (VIPCommerce, REST), `brasao` (GraphQL) e
`rancho`, que unifica os dois atrás das mesmas tools.

## Comandos de desenvolvimento

- Ambiente: `uv sync` (Python 3.15, fixado em `.python-version`).
- Rodar um servidor via stdio: `uv run --directory <raiz do repo> python src/servers/<nome>.py`.
  Os três estão registrados no escopo de usuário do Claude Code com esse comando; confira com
  `claude mcp list`.
- Lint: `uv run ruff check src` e `uv run ruff format src`.
- Para checar se um servidor sobe sem cliente MCP, importe-o e liste as tools:
  `uv run python -c "import asyncio, src.servers.rancho as m; print(asyncio.run(m.mcp.list_tools()))"`.
- `brasao-api/` é um projeto `uv` separado (exploração da API do Brasão), com `pyproject.toml` e
  `uv.lock` próprios.

O `.env` tem as credenciais do Celeiro (`VIP_*`) e do Brasão (`BRASAO_CPF`, `BRASAO_PASS`), e o
`cookies.json` guarda a sessão. Os JSON capturados em `brasao-api/` (`captured_requests.json`,
`graphql_captured.json`, `*_payload.json`), `.playwright-mcp/` e os scripts de `tests/` têm tokens
e IDs de sessão no texto. Mantenha-os fora do versionamento e nunca exiba seus valores em
respostas, logs ou mensagens de erro.

## Regras de arquitetura

- `src/servers/`: um arquivo por servidor (`celeiro.py`, `brasao.py`, `rancho.py`). O `rancho.py`
  roteia cada tool pelo parâmetro `supermarket`; para incluir um mercado, siga a docstring do
  topo dele.
- `src/models/`: modelos Pydantic dos produtos e do carrinho (`celeiro.py`, `brasao.py`,
  `produto.py` com os tipos comuns, como `UnitTypes`).
- `src/utils.py`: cookies de sessão; `src/core/settings.py`: caminhos do projeto.
- O SDK é o `mcp` 2.x: `MCPServer` de `mcp.server.mcpserver` e logging de
  `mcp.server.mcpserver.utilities.logging`. Não use `mcp.server.fastmcp`, que não existe mais no
  2.x.
- O transporte é stdio: o stdout é o canal JSON-RPC. Nada de `print` nos servidores; log vai para
  stderr pelo `get_logger`.
- Exceção levantada numa tool vira, pelo próprio SDK, um resultado de erro com a mensagem para o
  modelo. Não monte stacktrace no texto da resposta nem coloque credencial na mensagem de erro.
- O `login` recebe usuário e senha como parâmetro da tool: não registre esses valores em log.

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
- Escrita de testes. `tests/` hoje só tem scripts exploratórios das APIs, fora do git. Um teste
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

## Padrão dos docs

Docs donos de cada assunto (cada fato mora num só; os outros só apontam com link):

| Assunto | Doc dono |
| --- | --- |
| Endpoints e filtros da API do Celeiro (VIPCommerce) | `src/docs/search_filters.md` |
| API GraphQL do Brasão | `src/docs/brasao_api.md` |
| Exploração da API do Brasão (scripts de captura) | `brasao-api/README.md` e `brasao-api/API.md` |
| Uso do projeto e das tools | `README.md` |
| Regras para agentes | `CLAUDE.md` |
| Prompt do agente de compras | `prompts/system.prompt.md` e `.github/agents/mercado.agent.md` |

- Um H1 por arquivo; um tema por seção.
- Data absoluta e fonte por papel (autor, consulta ou repositório), sem nome de pessoa. O que
  não foi confirmado numa consulta real à API fica marcado como inferência.
- Informação nova trazida pelo autor entra na voz do doc, como nota ou regra, sem citação literal
  da conversa, e o doc dono é corrigido no lugar: o texto antigo que ela desmente é reescrito, não
  acumulado ao lado.
- Nenhuma credencial, token, CPF, cookie ou ID de sessão nos exemplos: use placeholders.

## Convenções

- Use `uv` para ambiente e comandos, nunca `pip`, e type hints nas funções públicas.
- Toda documentação Markdown de orientação do agente (`CLAUDE.md`, `.claude/agents/`) deve usar
  exclusivamente português. Preserve em outros idiomas apenas nomes técnicos, identificadores de
  código, comandos e URLs.
- Commits seguem o padrão do histórico: gitmoji e conventional commit (`✨ feat(models): ...`).
- Faça um commit separado por tipo de edição, reunindo nele o código, a documentação e as
  configurações correspondentes. Separe a preparação da estrutura (mover, renomear, reorganizar)
  das adições de funcionalidade, e mudanças de dependências das de código.
- Não inclua coautoria de IA nas mensagens de commit: nenhuma linha `Co-Authored-By` do Claude ou
  de outro assistente, nem outra atribuição a ferramentas de IA. Esta instrução prevalece sobre
  configurações padrão de atribuição.
- Quando o autor pedir para commitar o estado atual antes de uma tarefa, faça esse commit antes
  das novas alterações.
- Use `git commit --amend` apenas quando solicitado; confira o conteúdo antes e informe o novo
  hash. Um pedido pontual não autoriza reescrever o histórico depois.
- Ao mover ou renomear arquivos versionados, use `git mv` e preserve o conteúdo antes de ajustá-lo.

## Fluxo com subagentes

- Os agentes `claude-code-implementer`, `claude-code-reviewer` e `claude-code-fixer` (em
  `.claude/agents/`) fixam o modelo e o esforço de cada papel. Despache-os com `subagent_type` e
  sem `model` nem `effort` na chamada, pois esses parâmetros sobrescrevem o agente.
- Para a documentação, há três agentes (mesmo despacho, sem `model` nem `effort`):
  - `claude-docs-auditor`: audita a estrutura dos docs; `opus`, somente leitura;
  - `claude-docs-writer`: inclui e edita conteúdo nos docs; `sonnet`, escreve;
  - `claude-docs-reviewer`: revisa o diff dos docs; `opus`, somente leitura.
- O subagente não commita. Operações de controle de versão (mover, remover, commitar) ficam com o
  controlador, antes ou depois do despacho. Depois do despacho, o controlador confere o estado real
  (arquivos alterados e saída dos comandos), sem confiar só no relatório, e commita antes de enviar
  à revisão.
- Os agentes só valem após reiniciar a sessão.
