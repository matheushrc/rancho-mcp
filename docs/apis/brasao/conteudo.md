# Brasão: conteúdo do site

Encartes, receitas, páginas institucionais, links e notificações. Consultas públicas, sem
token, que o MCP ainda não usa.

> Validação de 29/11/2026 (fonte: consulta): as oito consultas abaixo, rodadas como estão escritas, devolvem dados.
>
> `ecommerceFlyers`, `dynamicForms`, `ecommercePages`, `hasProductsOffersClub` e `featuredLinks` só existem no site; o app não as tem (fonte: repositório, 29/11/2026).

---

## ecommerceFlyers

Retorna encartes/folhetos promocionais da loja.

| Argumento | Tipo | Obrigatório |
| --------- | ---- | ----------- |
| `storeId` | `ID` | Não         |

```graphql
query {
  ecommerceFlyers(storeId: "1") {
    id
    slug
    name
    images {
      url
      order
    }
    initialDate
    finalDate
  }
}
```

---

## recipes

Lista receitas disponíveis.

| Argumento   | Tipo     | Obrigatório |
| ----------- | -------- | ----------- |
| `storeId`   | `ID`     | Não\*       |
| `storeSlug` | `String` | Não\*       |
| `page`      | `Int`    | Não         |
| `pageSize`  | `Int`    | Não         |

\*Um dos dois é obrigatório: sem nenhum, a API responde `Field storeId or storeSlug is required` (fonte: consulta, 29/11/2026). O site usa `storeSlug`; o app usa `storeId`.

```graphql
query {
  recipes(storeSlug: "avenida", pageSize: 10) {
    records
    recipes {
      slug
    }
  }
}
```

---

## dynamicForms

Lista formulários dinâmicos da loja.

| Argumento | Tipo | Obrigatório |
| --------- | ---- | ----------- |
| `storeId` | `ID` | Não         |

```graphql
query {
  dynamicForms(storeId: "1") {
    id
    name
    description
    displayFooter
    slug
  }
}
```

---

## ecommercePages

Retorna páginas institucionais (FAQ, parceiros, links externos, etc).

| Argumento          | Tipo      | Obrigatório |
| ------------------ | --------- | ----------- |
| `ecommerceStoreId` | `String!` | **Sim**     |

```graphql
query {
  ecommercePages(ecommerceStoreId: "1") {
    ecommerceId
    active
    type
    pageData {
      ... on PageDataDefault {
        title
        description
        text
      }
      ... on PageDataOtherPage {
        title
        slug
        description
        text
      }
      ... on PageDataExternalLink {
        name
        url
        order
        targetBlank
      }
      ... on PageDataPartner {
        partners {
          name
          url
          image
          order
        }
      }
      ... on PageDataFaq {
        questions {
          question
          response
          order
        }
      }
    }
  }
}
```

---

## hasProductsOffersClub

Verifica se a loja tem ofertas do clube.

| Argumento | Tipo | Obrigatório |
| --------- | ---- | ----------- |
| `storeId` | `ID` | Não         |

```graphql
query {
  hasProductsOffersClub(storeId: "1") {
    exists
  }
}
```

---

## appTerms

Retorna termos de uso do aplicativo.

| Argumento | Tipo | Obrigatório |
| --------- | ---- | ----------- |
| -         | -    | -           |

```graphql
query {
  appTerms {
    version
    content
    type
    label
  }
}
```

---

## featuredLinks

Links em destaque (banners, promoções).

| Argumento          | Tipo      | Obrigatório |
| ------------------ | --------- | ----------- |
| `ecommerceStoreId` | `String!` | **Sim**     |

```graphql
query {
  featuredLinks(ecommerceStoreId: "1") {
    ecommerceId
    name
    active
    order
    image
    type
    action {
      ... on ActionViewDepartment {
        departmentId
        slug
      }
      ... on ActionExternalLink {
        to
      }
      ... on ActionViewProduct {
        productId
        modelId
        slug
      }
      ... on ActionSearch {
        search
        sortBy
      }
    }
  }
}
```

---

## homeNotifications

Notificações exibidas na home.

| Argumento | Tipo | Obrigatório |
| --------- | ---- | ----------- |
| -         | -    | -           |

```graphql
query {
  homeNotifications {
    storeId
    storeEcommerceId
    ecommerceId
    name
    text
    order
    image
    link
    initialDate
    finalDate
    active
    type
    action {
      ... on ActionViewDepartment {
        departmentId
        slug
      }
      ... on ActionExternalLink {
        to
      }
      ... on ActionViewProduct {
        productId
        modelId
        slug
      }
    }
  }
}
```

---
