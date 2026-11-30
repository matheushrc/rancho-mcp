# Brasão: autenticação

Login com CPF e senha. O `accessToken` devolvido vai nas outras operações autenticadas como
`Authorization: Bearer <token>`. É a mutation da tool `login`, com o texto em
`src/queries/brasao.py` (`BrasaoQueries.LOGIN`).

> Validação de 29/11/2026 (fonte: consulta autenticada): `login` executado com a credencial do autor, devolve o `accessToken`.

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
