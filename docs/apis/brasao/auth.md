# Brasão: autenticação

Login com CPF e senha. O `accessToken` devolvido vai nas outras operações autenticadas como
`Authorization: Bearer <token>`. O texto da mutation está em `src/queries/brasao.py`
(`BrasaoQueries.LOGIN`); o servidor a executa na sessão do Brasão (ver
[ARCHITECTURE.md](../../ARCHITECTURE.md#autenticação)).

> Validação de 29/11/2026 (fonte: consulta autenticada): `login` executado, devolve o `accessToken`.

O `accessToken` é um JWT com `exp` 24 h depois do `iat`. A resposta do `login` traz só
`accessToken` e `consumer`, sem `refreshToken`: não há renovação, e o token novo vem de um novo
login (fonte: consulta autenticada, 30/11/2026).

---

## login (mutation)

Realiza login do usuário e retorna token JWT.

| Argumento  | Tipo      | Obrigatório |
| ---------- | --------- | ----------- |
| `username` | `String!` | **Sim**     |
| `password` | `String!` | **Sim**     |
| `push`     | `Push`    | Não         |

`push` é enviado pelo app (fonte: repositório, 29/11/2026; não testado). O MCP não o usa.

**Headers de resposta importantes:**

- `set-cookie` contém o token de sessão (geralmente não presente neste endpoint, mas verifique)

```graphql
mutation login($username: String!, $password: String!) {
  login(username: $username, password: $password) {
    accessToken
    refreshToken {
      token
    }
    consumer {
      id
      name
      email
      phone
    }
  }
}
```

**Variáveis:**

```json
{
  "username": "<CPF>",
  "password": "<senha>"
}
```

---
