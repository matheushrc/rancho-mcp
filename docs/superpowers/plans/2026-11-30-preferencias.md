# Preferências de compra pelo MCP: plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** tools `get_shopping_preferences` e `set_shopping_preference` nos servidores `brasao` e
`rancho`, lendo e gravando o mesmo `compras/README.md` no stdio (Desktop) e nos containers.

**Architecture:** um módulo `src/tools/preferences.py` com a leitura, a edição atômica de uma
linha e o caminho do arquivo; as tools dos dois servidores só o chamam. O `docker-compose.yml`
monta `./compras` em `/app/compras` e roda com o usuário do host.

**Tech Stack:** Python 3.15, `mcp` 2.x (`MCPServer`, `ToolError`), Pydantic, pytest (novo, grupo
dev), Docker Compose.

**Spec:** `docs/superpowers/specs/2026-11-30-preferencias-design.md`

---

## Global Constraints

- Leia o `CLAUDE.md` da raiz: regras de arquitetura, `ToolError`, sem `print`, `uv` (nunca `pip`),
  type hints, commits com gitmoji + conventional commit e sem linha `Co-Authored-By`.
- Formato do arquivo: título `# Preferências de compra`, linha em branco, uma linha por categoria
  `- **Categoria:** regra`, sem quebrar a regra em várias linhas.
- Caminho: `RANCHO_PREFERENCES_FILE` (ambiente ou `.env`, carregado como em
  `src/tools/session.py::_load_env`); sem ela, `<raiz do repo>/compras/README.md`.
- Categoria casa sem diferença de maiúscula e acento; categoria nova entra antes de
  "Demais produtos" (ou no fim, se não houver).
- Escrita atômica: arquivo temporário no mesmo diretório + `os.replace`.
- `set_shopping_preference` grava sem pedir confirmação.
- No `rancho`, as duas tools não recebem `supermarket`.
- Container nunca como root.
- `compras/` não é versionado: nada dele entra em commit. `tests/` é ignorado pelo git: os testes
  ficam só na worktree local (não tente commitá-los).
- Lint: `uv run ruff check src scripts` e `uv run ruff format src scripts`.
- Conteúdo de `docs/` e `README.md` é do `claude-docs-writer` (Task 4, despachada pelo controlador).

---

## Review Focus

- Regra com quebra de linha ou espaços repetidos: vira uma linha só, com espaços simples
  (`test_set_collapses_newlines`).
- Linhas que não são preferência (título, texto livre, linhas em branco) continuam intactas depois
  de gravar (`test_set_preserves_other_lines`).
- Arquivo ou diretório inexistente: ler devolve lista vazia; gravar cria o arquivo com o título
  (`test_read_missing_file`, `test_set_creates_file`).
- Categoria ou regra vazia (só espaços) e categoria com `**` ou `:`: `ToolError` sem gravar
  (`test_set_rejects_invalid`).
- "macarrao" grava na linha "Macarrão" existente, mantendo o nome original da categoria
  (`test_set_matches_accent_and_case`).

---

### Task 1: pytest no grupo dev

**Files:**
- Modify: `pyproject.toml` (`[dependency-groups].dev`), `uv.lock`

**Interfaces:**
- Produces: `uv run pytest` disponível.

- [ ] **Step 1:** `uv add --dev pytest`
- [ ] **Step 2:** `uv run pytest --version` imprime a versão.
- [ ] **Step 3: Commit**

```bash
git add pyproject.toml uv.lock
git commit -m "➕ chore(deps): pytest no grupo dev"
```

---

### Task 2: módulo de preferências

**Files:**
- Create: `src/models/preferences.py`, `src/tools/preferences.py`
- Test: `tests/test_preferences.py` (local, ignorado pelo git)

**Interfaces:**
- Produces:
  - `src/models/preferences.py`: `class ShoppingPreference(BaseModel)` com `category: str` e
    `rule: str` (descrições em inglês, como os outros modelos).
  - `src/tools/preferences.py`:
    - `PREFERENCES_TITLE = "# Preferências de compra"`
    - `preferences_path() -> Path`
    - `read_preferences(path: Path) -> list[ShoppingPreference]`
    - `upsert_preference(path: Path, category: str, rule: str) -> list[ShoppingPreference]`
      (devolve a lista completa depois de gravar; levanta `ToolError` para entrada inválida).

- [ ] **Step 1: Write the failing tests** em `tests/test_preferences.py`, todos com `tmp_path`:

```python
SAMPLE = (
    "# Preferências de compra\n\n"
    "- **Leite:** sempre o mais barato.\n"
    "- **Macarrão:** só Galo ou Barilla.\n"
    "- **Demais produtos:** o mais barato por unidade.\n"
)

def test_read_parses_lines(tmp_path):
    p = tmp_path / "README.md"; p.write_text(SAMPLE, encoding="utf-8")
    prefs = read_preferences(p)
    assert [(x.category, x.rule) for x in prefs] == [
        ("Leite", "sempre o mais barato."),
        ("Macarrão", "só Galo ou Barilla."),
        ("Demais produtos", "o mais barato por unidade."),
    ]

def test_read_missing_file(tmp_path):
    assert read_preferences(tmp_path / "nada" / "README.md") == []

def test_set_replaces_only_that_line(tmp_path):
    p = tmp_path / "README.md"; p.write_text(SAMPLE, encoding="utf-8")
    upsert_preference(p, "Leite", "só integral.")
    assert p.read_text(encoding="utf-8") == SAMPLE.replace("sempre o mais barato.", "só integral.")

def test_set_matches_accent_and_case(tmp_path):
    p = tmp_path / "README.md"; p.write_text(SAMPLE, encoding="utf-8")
    upsert_preference(p, "macarrao", "só Barilla.")
    text = p.read_text(encoding="utf-8")
    assert "- **Macarrão:** só Barilla.\n" in text and text.count("Macarr") == 1

def test_set_new_category_before_demais(tmp_path):
    p = tmp_path / "README.md"; p.write_text(SAMPLE, encoding="utf-8")
    upsert_preference(p, "Café", "só Pilão.")
    lines = p.read_text(encoding="utf-8").splitlines()
    assert lines[-2:] == ["- **Café:** só Pilão.", "- **Demais produtos:** o mais barato por unidade."]

def test_set_new_category_at_end_without_demais(tmp_path):
    p = tmp_path / "README.md"; p.write_text("# Preferências de compra\n\n- **Leite:** x.\n", encoding="utf-8")
    upsert_preference(p, "Café", "y.")
    assert p.read_text(encoding="utf-8").endswith("- **Leite:** x.\n- **Café:** y.\n")

def test_set_creates_file(tmp_path):
    p = tmp_path / "compras" / "README.md"
    upsert_preference(p, "Leite", "x.")
    assert p.read_text(encoding="utf-8") == "# Preferências de compra\n\n- **Leite:** x.\n"

def test_set_collapses_newlines(tmp_path):
    p = tmp_path / "README.md"; p.write_text(SAMPLE, encoding="utf-8")
    upsert_preference(p, "Leite", "só líquido,\n  sempre   o mais barato.")
    assert "- **Leite:** só líquido, sempre o mais barato.\n" in p.read_text(encoding="utf-8")

def test_set_preserves_other_lines(tmp_path):
    text = SAMPLE + "\nObservação livre que não é preferência.\n"
    p = tmp_path / "README.md"; p.write_text(text, encoding="utf-8")
    upsert_preference(p, "Leite", "y.")
    out = p.read_text(encoding="utf-8")
    assert out == text.replace("sempre o mais barato.", "y.")

@pytest.mark.parametrize("category,rule", [("", "x"), ("  ", "x"), ("Leite", "  "), ("A**B", "x"), ("A:B", "x")])
def test_set_rejects_invalid(tmp_path, category, rule):
    p = tmp_path / "README.md"; p.write_text(SAMPLE, encoding="utf-8")
    with pytest.raises(ToolError):
        upsert_preference(p, category, rule)
    assert p.read_text(encoding="utf-8") == SAMPLE

def test_path_from_env(tmp_path, monkeypatch):
    monkeypatch.setenv("RANCHO_PREFERENCES_FILE", str(tmp_path / "p.md"))
    assert preferences_path() == tmp_path / "p.md"

def test_path_default(monkeypatch):
    monkeypatch.delenv("RANCHO_PREFERENCES_FILE", raising=False)
    assert preferences_path() == ROOT / "compras" / "README.md"
```

`ROOT` vem de `src.tools.session`. Em `test_path_default`, o `.env` real pode definir a variável:
se `_load_env` for usado, garanta que o teste não dependa do `.env` (por exemplo,
`monkeypatch.setattr` no carregador).

- [ ] **Step 2:** `uv run pytest tests/test_preferences.py -q` → falha por import.
- [ ] **Step 3: Implement** os dois arquivos. Linha de preferência casa com
  `^- \*\*(?P<category>[^*]+?):\*\* (?P<rule>.*)$`. Comparação de categoria: `unicodedata`
  NFKD sem marcas combinantes + `casefold()` + `strip()`. A regra é normalizada com
  `" ".join(rule.split())`. Na gravação, mantém o nome de categoria já existente. Escrita: cria o
  diretório pai se faltar, grava num `tempfile.NamedTemporaryFile(dir=path.parent, delete=False)`
  e `os.replace`. Mensagens de `ToolError` em inglês, sem conteúdo do arquivo.
- [ ] **Step 4:** `uv run pytest tests/test_preferences.py -q` → todos passam; ruff check/format ok.
- [ ] **Step 5: Commit** (só `src/`; `tests/` é ignorado)

```bash
git add src/models/preferences.py src/tools/preferences.py
git commit -m "✨ feat(preferences): leitura e gravação atômica das preferências de compra"
```

---

### Task 3: tools e instruções nos dois servidores

**Files:**
- Modify: `src/tools/brasao.py`, `src/tools/rancho.py`, `src/tools/__init__.py`,
  `src/tools/instructions.py`
- Test: `tests/test_preferences_tools.py` (local)

**Interfaces:**
- Consumes: `preferences_path`, `read_preferences`, `upsert_preference`, `ShoppingPreference`
  (Task 2).
- Produces (nos dois módulos de tools, mesmos nomes e assinaturas):
  - `async def get_shopping_preferences() -> list[ShoppingPreference]`
  - `async def set_shopping_preference(category: str, rule: str) -> list[ShoppingPreference]`
  - Registradas no fim de `BRASAO_TOOLS` e `RANCHO_TOOLS` (brasao 22 tools, rancho 23).

- [ ] **Step 1: Write the failing tests** em `tests/test_preferences_tools.py`:

```python
async def test_tools_registered():
    for m in (srv_brasao, srv_rancho):
        names = {t.name for t in await m.mcp.list_tools()}
        assert {"get_shopping_preferences", "set_shopping_preference"} <= names

async def test_rancho_tools_have_no_supermarket():
    tools = {t.name: t for t in await srv_rancho.mcp.list_tools()}
    for n in ("get_shopping_preferences", "set_shopping_preference"):
        assert "supermarket" not in tools[n].inputSchema.get("properties", {})

async def test_set_then_get_round_trip(tmp_path, monkeypatch):
    monkeypatch.setenv("RANCHO_PREFERENCES_FILE", str(tmp_path / "p.md"))
    out = await brasao_tools.set_shopping_preference("Café", "só Pilão.")
    assert [(p.category, p.rule) for p in out] == [("Café", "só Pilão.")]
    got = await rancho_tools.get_shopping_preferences()
    assert [(p.category, p.rule) for p in got] == [("Café", "só Pilão.")]

def test_instructions_mention_preferences():
    for text in (BRASAO_INSTRUCTIONS, RANCHO_INSTRUCTIONS):
        assert "get_shopping_preferences" in text and "set_shopping_preference" in text
```

Use `pytest.mark.anyio` ou `asyncio.run` conforme o que estiver instalado (pytest puro: envolva
em `asyncio.run`). Confira o nome do atributo do schema (`inputSchema` ou `input_schema`) no
objeto que `list_tools()` devolve no `mcp` 2.x.

- [ ] **Step 2:** `uv run pytest tests/test_preferences_tools.py -q` → falha.
- [ ] **Step 3: Implement.** Docstrings em inglês (contrato com o modelo):
  - `get_shopping_preferences`: "Returns the user's shopping preferences (brands, price
    criteria, delivery). Call it before building a shopping list or filling the cart, and follow
    them."
  - `set_shopping_preference`: "Saves one shopping preference, creating or replacing the line of
    that category. Call it whenever the user states a preference (e.g. "na minha preferência…"),
    without asking for confirmation. `category`: short name such as "Macarrão"; matches an
    existing one ignoring case and accents. `rule`: the whole preference for the category in one
    sentence; it replaces the previous rule, so include what still applies." Retorna a lista
    completa.
  - `instructions.py`: nova seção `_PREFERENCIAS` nas duas instruções, antes de `_BUSCA`:
    chamar `get_shopping_preferences` antes de montar lista ou carrinho e seguir as regras;
    chamar `set_shopping_preference` quando o usuário disser uma preferência, sem pedir
    confirmação, juntando à regra o que ainda vale da anterior.
- [ ] **Step 4:** pytest dos dois arquivos passa; `uv run python -c "import asyncio,
  src.servers.rancho as m, src.servers.brasao as b; print(len(asyncio.run(m.mcp.list_tools())),
  len(asyncio.run(b.mcp.list_tools())))"` imprime `23 22`; ruff ok.
- [ ] **Step 5: Docs** (controlador despacha o `claude-docs-writer`, revisão pelo
  `claude-docs-reviewer`): `docs/ARCHITECTURE.md` com as duas tools, contagem 22/23,
  `src/tools/preferences.py`, `src/models/preferences.py` e `RANCHO_PREFERENCES_FILE`;
  `uv run python scripts/docs_sumario.py --check` rc 0.
- [ ] **Step 6: Commit** (código e o doc correspondente juntos, regra do `CLAUDE.md`)

```bash
git add src/tools/brasao.py src/tools/rancho.py src/tools/__init__.py src/tools/instructions.py docs/ARCHITECTURE.md docs/SUMARIO.md
git commit -m "✨ feat(tools): get_shopping_preferences e set_shopping_preference nos dois servidores"
```

---

### Task 4: container e docs

**Files:**
- Modify: `docker-compose.yml`, `README.md` (seção "Uso em container"), `docs/SUMARIO.md`

**Interfaces:**
- Consumes: as tools da Task 3.

- [ ] **Step 1:** no anchor `x-mcp` do `docker-compose.yml`: `volumes: ["./compras:/app/compras"]`
  e `user: "${HOST_UID:-1000}:${HOST_GID:-1000}"`; comentário curto do porquê (gravar as
  preferências do host sem root).
- [ ] **Step 2: Verify** (na worktree, sem derrubar os containers do repositório principal:
  use `docker compose -p rancho-pref-test run --rm --no-deps -v "$PWD/compras-teste:/app/compras"
  brasao python -c "..."` com um diretório temporário de teste): dentro do container,
  `upsert_preference(preferences_path(), "Teste", "x.")` grava; no host, o arquivo pertence ao
  UID do usuário e `id -u` no container ≠ 0. Apague o diretório de teste depois.
- [ ] **Step 3: Docs** (controlador despacha o `claude-docs-writer`, revisão pelo
  `claude-docs-reviewer`): `README.md`, seção "Uso em container" (volume `compras/`, usuário do
  host, reconstruir com `docker compose up -d --build`); `docs/SUMARIO.md` regenerado.
- [ ] **Step 4: Commit**

```bash
git add docker-compose.yml README.md docs/SUMARIO.md
git commit -m "🔧 chore(docker): pasta compras montada nos containers com o usuário do host"
```

Depois do merge (fora da worktree, pelo controlador): `docker compose up -d --build` no
repositório principal e atualizar a memória do agente (usar a tool em vez de editar o arquivo).

---
