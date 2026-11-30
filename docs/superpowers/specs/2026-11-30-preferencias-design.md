# Preferências de compra pelo MCP: design

Status: proposta, aguardando aprovação do autor (30/11/2026).

---

## Intenção

As preferências de compra do autor (marcas, critério de preço, forma de entrega, exceções como "a
Pepsi Twist conta como zero") estão em `compras/README.md`, que só o Claude Code lê quando
trabalha no repositório. No Claude Desktop o modelo não as conhece e monta a compra sem elas. O
objetivo é que qualquer cliente do MCP leia e grave as mesmas preferências.

Faz parte de uma série de melhorias pedidas pelo autor em 30/11/2026 (ordem combinada:
preferências, aviso de atacado no carrinho, preço por kg/L no servidor, faixa de preço com mais
páginas, promoções, repetir pedido, testes). Este design cobre só as preferências; as exceções de
"zero" ficam como preferências comuns.

---

## Objetivos

- Tool para ler as preferências, chamada antes de montar lista ou carrinho.
- Tool para gravar uma preferência quando o autor disser "na minha preferência…", sem pedir
  confirmação (regra do autor já em uso).
- O mesmo arquivo para o Desktop (stdio, roda da pasta do repositório) e para o Claude Code (HTTP,
  containers).

---

## Não objetivos

- Apagar preferência por tool.
- Histórico ou versionamento das preferências.
- Escolha automática de produtos pelas preferências: o modelo continua decidindo, lendo as regras.

---

## Anti-objetivos

- Uma gravação que apague ou embaralhe as outras linhas do arquivo.
- Container rodando como root para conseguir gravar.
- Preferências no git (`compras/` não é versionado).

---

## Abordagens

Consideradas para o Desktop e os containers verem o mesmo arquivo:

- **A. Montar `./compras` nos containers** (escolhida pelo autor). Um arquivo só; o que um cliente
  grava o outro vê na hora. Custo: o container grava numa pasta do host e precisa do usuário certo.
- **B. Arquivo fora do repositório**, caminho no `.env`, montado nos containers. Igual ao A, mas
  tira as preferências do lugar onde o autor as mantém.
- **C. Só o Desktop grava; containers sem acesso.** Mais simples, mas o Claude Code não vê as
  preferências pela tool. Não resolve.

---

## Decidido

- Arquivo: `compras/README.md`, formato atual: título `# Preferências de compra` e uma linha por
  categoria, `- **Categoria:** regra`, sem quebrar a regra em várias linhas.
- Caminho configurável por `RANCHO_PREFERENCES_FILE` (ambiente ou `.env`); sem ela, `compras/README.md`
  na raiz do repositório.
- `get_shopping_preferences()`: devolve as preferências (categoria e regra de cada linha).
- `set_shopping_preference(category, rule)`: cria ou substitui só a linha da categoria.
  - A categoria casa sem diferença de maiúscula e acento ("macarrão" = "Macarrão").
  - Categoria nova entra antes de "Demais produtos"; se ela não existir, no fim.
  - Escrita atômica (arquivo temporário e troca), para dois servidores gravando juntos não
    corromperem o arquivo.
  - Sem confirmação; a instrução do servidor diz quando chamá-la.
- As duas tools nos dois servidores (`brasao` e `rancho`); no `rancho`, sem `supermarket`, porque a
  preferência vale para qualquer mercado.
- Instruções do servidor: chamar `get_shopping_preferences` antes de montar lista ou carrinho, e
  `set_shopping_preference` quando o usuário disser uma preferência.
- Container: `docker-compose.yml` monta `./compras` em `/app/compras` e roda com o usuário do host,
  nunca root.
- Docs: `ARCHITECTURE.md` (tools e contagem) e a seção de container do `README.md`.
- O Claude Code passa a usar a tool em vez de editar o arquivo direto (memória do agente).

---

## Fica com o implementador

- Como o container recebe o usuário do host (por exemplo `user:` no compose com UID/GID do `.env`).
- Arquivo ausente: criar com o título ao gravar; ao ler, devolver lista vazia com aviso.
- Formato de retorno das tools (modelo Pydantic com `category` e `rule`, ou o texto).
- Onde mora o código (um helper em `src/tools/` e as tools em `brasao.py` e `rancho.py`).

---
