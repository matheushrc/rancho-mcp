# Brasão: autenticação

Login com CPF e senha. O `accessToken` devolvido vai nas outras operações autenticadas como
`Authorization: Bearer <token>`. É a mutation da tool `login`, com o texto em
`src/queries/brasao.py` (`BrasaoQueries.LOGIN`).

> Validação de 29/11/2026 (fonte: consulta): não executada, para não fazer login com credencial real.

## login (mutation)

Realiza login do usuário e retorna token JWT.

| Argumento  | Tipo      | Obrigatório |
| ---------- | --------- | ----------- |
| `username` | `String!` | **Sim**     |
| `password` | `String!` | **Sim**     |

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
