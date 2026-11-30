# Padrão dos docs

Regras que o documentador segue e o revisor de docs confere.

---

## Pastas e docs donos

Cada fato mora num só doc dono; os outros só apontam com link para ele.

| Assunto | Doc dono |
| --- | --- |
| Servidores, tools por mercado, autenticação e modelos | `docs/ARCHITECTURE.md` |
| Problemas conhecidos | `docs/KNOWN_PROBLEMS.md` |
| API GraphQL do Brasão, um arquivo por assunto (índice no README) | `docs/apis/brasao/` |
| Este padrão | `docs/PADRAO-DOCS.md` |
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
- Ficam fora dos divisores: `docs/.old-docs/**`, `docs/apis/**` (referência extensa de API),
  `CLAUDE.md` e `.claude/**`.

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

1. Ache o doc dono do assunto na tabela acima.
2. Leia só a seção dona (`offset` e `limit` do `Read`).
3. Edite a seção, sem duplicar o fato em outro doc. Doc novo entra na tabela acima no mesmo
   commit.

---
