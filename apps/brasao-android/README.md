# App Android do Brasão

Guarda o app Android do Brasão e os scripts que leem o app. Pacote `inovatech.mercafacil.brasao.supmercados`; a versão lida e as contagens de operações estão no cabeçalho do [operacoes-app.graphql](../../docs/apis/brasao/operacoes-app.graphql). O app é React Native com Hermes: o texto das operações GraphQL fica como string em `assets/index.android.bundle`, dentro do `base.apk` (fonte: repositório, 29/11/2026).

---

## APKs

`apk/` tem `base.apk`, `split_config.arm64_v8a.apk`, `split_config.en.apk` e `split_config.xxxhdpi.apk`. Fica fora do git (`.gitignore`), por ter cerca de 91 MB. Os scripts leem só o `base.apk`.

---

## Scripts

Rodam da raiz do repositório.

| Script | Comando | O que faz |
| --- | --- | --- |
| `puxar_apk.sh` | `bash apps/brasao-android/puxar_apk.sh` | puxa os APKs do celular por adb e mostra `versionName` e `versionCode`; exige depuração USB ativa e autorizada |
| `extrair_operacoes.py` | `uv run --with graphql-core python apps/brasao-android/extrair_operacoes.py` | regenera o [operacoes-app.graphql](../../docs/apis/brasao/operacoes-app.graphql): operações em ordem alfabética, depois os fragments, com o cabeçalho de comentários `#` mantido; o `graphql-core` não é dependência do projeto |
| `buscar_texto.py` | `uv run python apps/brasao-android/buscar_texto.py "<texto>" [...]` | busca o termo nas strings do bundle, em UTF-8 e UTF-16LE (o Hermes guarda em UTF-16LE as strings com acento), sem diferenciar maiúsculas; mostra até 5 ocorrências por termo (`--limite`), cada uma com o contexto e o encoding. Serve para achar textos de tela, chaves de tradução e campos fora das operações |

---

## Versão nova do app

1. Puxar os APKs com `puxar_apk.sh`.
2. Regenerar as operações com `extrair_operacoes.py`.
3. Atualizar no cabeçalho do `.graphql` a versão, da saída do `puxar_apk.sh`, e as contagens, da saída do `extrair_operacoes.py`.
4. Conferir o diff.

---
