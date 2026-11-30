"""Documentos GraphQL do Brasão (Mercafacil), usados por `src/repositories/brasao.py`."""

import textwrap


class BrasaoQueries:
    """Queries e mutations do gateway GraphQL do Brasão, documentadas em `docs/apis/brasao/`."""

    LIST_STORES = textwrap.dedent("""
        query {
          stores(showOnHomepage: true) {
            id
            name
            slug
            hasDelivery
            hasPickUp
            address {
              street
              number
              neighborhood
              city {
                name
                state { federativeUnit }
              }
            }
          }
        }
    """)

    SEARCH_PRODUCTS = textwrap.dedent("""
        query SearchProducts(
          $storeId: String!
          $page: Int!
          $pageSize: Int!
          $search: String
          $sortBy: ProductSortByType
          $departmentId: String
          $price: ProductPriceRangeInput
        ) {
          ecommerceProducts(
            storeId: $storeId
            page: $page
            pageSize: $pageSize
            search: $search
            sortBy: $sortBy
            departmentId: $departmentId
            price: $price
          ) {
            page
            records
            products {
              id
              modelId
              name
              slug
              image
              price
              priceWithDiscount
              discount
              brand
              department
              stock
              weighable
              unitOfMeasurement { name abbreviation }
            }
          }
        }
    """)

    LIST_DEPARTMENTS = textwrap.dedent("""
        query GetDepartments($id: String!) {
          store(id: $id) {
            departments {
              id
              name
              slug
              children { id name slug }
            }
          }
        }
    """)

    CART = textwrap.dedent("""
        query Cart($storeId: ID!) {
          cart(storeId: $storeId) {
            consumerId
            storeId
            subTotal
            cartTotalValue
            quantityOfItems
            cartItems {
              id
              quantity
              price
              discount
              product { id name }
            }
          }
        }
    """)

    ADD_OR_UPDATE_CART_ITEM = textwrap.dedent("""
        mutation AddOrUpdateCartItem($data: AddOrUpdateCartItemInput!) {
          addOrUpdateCartItem(data: $data) {
            cartItem {
              id
              quantity
              price
              discount
              remarks
              product {
                id
                modelId
                name
                slug
                image
                price
                priceWithDiscount
                discount
                brand
                department
                stock
                weighable
                unitOfMeasurement { name abbreviation }
              }
            }
          }
        }
    """)

    SET_CART_ITEM_REMARKS = textwrap.dedent("""
        mutation SetCartItemRemarks($data: SetCartItemRemarksInput!) {
          setCartItemRemarks(data: $data) {
            message
            __typename
          }
        }
    """)

    LOGIN = textwrap.dedent("""
        mutation Login($username: String!, $password: String!) {
          login(username: $username, password: $password) {
            accessToken
            consumer {
              id
              name
              email
            }
          }
        }
    """)
