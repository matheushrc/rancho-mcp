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

    ADD_OR_UPDATE_CART_ITEM_V2 = textwrap.dedent("""
        mutation AddOrUpdateCartItemV2($data: AddOrUpdateShowcaseCartItemInput!) {
          addOrUpdateCartItemV2(data: $data) {
            cartItem {
              id
              quantity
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

    ORDERS = textwrap.dedent("""
        query Orders($page: Int!, $pageSize: Int!) {
          orders(page: $page, pageSize: $pageSize) {
            page
            pages
            results {
              id
              orderStatus
              createdDate
              scheduledDate
              deliveryType
              quantityItems
              orderTotalValue
              store { id name }
            }
          }
        }
    """)

    ORDER_DETAILS = textwrap.dedent("""
        query OrderDetails($orderId: ID!) {
          order(id: $orderId) {
            id
            orderStatus
            createdDate
            scheduledDate
            initialScheduledTime
            finalScheduledTime
            deliveryType
            quantityItems
            orderTotalValue
            shippingCost
            remarks
            store { id name }
            orderItems {
              name
              quantity
              price
              product { id }
            }
          }
        }
    """)

    SHOPPING_LISTS = textwrap.dedent("""
        query ShoppingLists {
          shoppingLists {
            id
            name
            items { checked modelId }
          }
        }
    """)

    SHOPPING_LIST_DETAILS = textwrap.dedent("""
        query ShoppingListDetails(
          $shoppingListId: String!
          $storeId: String!
          $page: Float!
          $pageSize: Float!
        ) {
          shoppingListItems(
            id: $shoppingListId
            storeId: $storeId
            page: $page
            pageSize: $pageSize
          ) {
            records
            items {
              checked
              modelId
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

    CREATE_SHOPPING_LIST = textwrap.dedent("""
        mutation CreateShoppingList($name: String!) {
          createShoppingList(name: $name) {
            id
            name
          }
        }
    """)

    SYNC_ITEM_TO_SHOPPING_LISTS = textwrap.dedent("""
        mutation SyncItemToShoppingLists($modelId: String!, $shoppingListIds: [String!]!) {
          syncItemToShoppingLists(modelId: $modelId, shoppingListIds: $shoppingListIds) {
            success
          }
        }
    """)

    DELETE_SHOPPING_LIST_ITEMS = textwrap.dedent("""
        mutation DeleteShoppingListItems($shoppingListId: String!, $modelIds: [String!]) {
          deleteShoppingListItems(shoppingListId: $shoppingListId, modelIds: $modelIds) {
            success
          }
        }
    """)
