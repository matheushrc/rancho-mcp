# Padrão dos docs

Regras que o documentador segue e o revisor de docs confere. O `docs/SUMARIO.md` é o índice dos docs.

---

## Pastas e docs donos

Cada fato mora num só doc dono; os outros só apontam com link para ele.

| Assunto | Doc dono |
| --- | --- |
| Servidores, tools por mercado, autenticação e modelos | `docs/ARCHITECTURE.md` |
| Problemas conhecidos | `docs/KNOWN_PROBLEMS.md` |
| API GraphQL do Brasão, um arquivo por assunto (índice no README) | `docs/apis/brasao/` |
| Este padrão | `docs/PADRAO-DOCS.md` |
| Índice dos `.md` versionados, gerado por `scripts/docs_sumario.py` | `docs/SUMARIO.md` |
| App Android do Brasão: APKs e scripts que leem o app | `apps/brasao-android/README.md` |
| Uso do projeto | `README.md` |
| Regras para agentes | `CLAUDE.md` |
| Prompt do agente de compras | `prompts/system.prompt.md` e `.github/agents/mercado.agent.md` |

- `docs/.old-docs/`: histórico arquivado (`brasao-api/`, a exploração da API do Brasão);
  só recebe caminhos corrigidos.

---

## Estrutura de um arquivo

- Um H1 por arquivo.
- Cada seção de nível 2 a 4 termina com uma linha `---`, com uma linha em branco antes. O texto
  de introdução do H1 também fecha com `---`. A exceção é um título colado no H1, sem texto entre
  os dois.
- Sem a linha em branco, o `---` transforma o texto anterior num título `##` (título setext).
- `---` na linha 1 vira frontmatter YAML: o divisor nunca vem antes do H1.
- Um tema por seção.
- Ficam fora dos divisores, e no sumário aparecem só com o título: `docs/.old-docs/**`,
  `CLAUDE.md`, `.claude/**`, `prompts/**` e `.github/**` (os dois últimos são prompts lidos pelo
  agente de compras). O `docs/SUMARIO.md`, gerado, também fica fora. Os `.md` de `docs/apis/**`
  seguem a regra.
- Os comandos que corrigem e conferem os divisores estão em "Como incluir ou alterar algo".

---

## Conteúdo

- Data absoluta e a fonte por papel (autor, consulta ou repositório), sem nome de pessoa. O que
  não foi confirmado numa consulta real à API fica marcado como inferência.
- Português, sem limite de colunas na prosa.
- Nenhuma credencial, token, CPF, cookie, ID de sessão, de pedido ou de endereço nos exemplos:
  use placeholders (`<CPF>`, `<senha>`, `<jwt>`, `<address-id>`).

---

## Informação nova do autor

- Sem citação literal da conversa: a mensagem exata não é salva.
- O fato entra na voz do doc, como nota ou regra, com a fonte por papel e a data. Exemplo:
  "fonte: autor, 29/11/2026".
- O doc dono é corrigido no lugar: o texto antigo que a informação desmente é reescrito, e não
  acumulado ao lado.

---

## Como incluir ou alterar algo

1. Consulte o `docs/SUMARIO.md`, antes de procurar um assunto com `grep`, e a tabela acima para
   achar o doc dono.
2. Leia só a seção dona, pelo intervalo de linhas do sumário (`offset` e `limit` do `Read`).
3. Edite a seção, sem duplicar o fato em outro doc. Doc novo entra na tabela acima no mesmo
   commit.
4. Arquivo criado só entra no sumário depois do `git add`, feito pelo controlador (o script lê o
   `git ls-files`).
5. Regenere o sumário com `uv run python scripts/docs_sumario.py` e confira divisores e sumário
   com `--check`. `--inserir-divisores` corrige os divisores mecanicamente. Os três rodam à
   mão: não há pre-commit.

---
