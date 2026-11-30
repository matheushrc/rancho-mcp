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
              wholesale { price minimunQuantity }
              clubSale {
                minimunQuantity
                maximunQuantity
                discount
                price
                priceWithDiscount
                endDate
              }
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
                wholesale { price minimunQuantity }
                clubSale {
                  minimunQuantity
                  maximunQuantity
                  discount
                  price
                  priceWithDiscount
                  endDate
                }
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

    ADDRESSES = textwrap.dedent("""
        query Addresses {
          me {
            addresses {
              id
              postalCode
              street
              neighborhood
              number
              complement
              city {
                name
                state { federativeUnit }
              }
              main
            }
          }
        }
    """)

    CONSUMER_NAME = textwrap.dedent("""
        query ConsumerName {
          me { name }
        }
    """)

    CART_DELIVERY_TYPES = textwrap.dedent("""
        query CartDeliveryTypes($storeId: ID!, $addressId: ID) {
          cartDeliveryTypes(storeId: $storeId, addressId: $addressId) {
            deliveryTypes {
              deliveryType
              minPrice
              deliversAddress
            }
          }
        }
    """)

    DELIVERY_SCHEDULE = textwrap.dedent("""
        query DeliverySchedule($storeId: ID!, $addressId: ID!) {
          cartDeliverySchedule(storeId: $storeId, addressId: $addressId) {
            deliveries {
              id
              name
              deliveryPrice
              minOrderPrice
              warningMessage
              scheduleDates {
                date
                scheduleTimeRanges {
                  id
                  fromTime
                  toTime
                  price
                  disabled
                }
              }
            }
          }
        }
    """)

    CART_PICK_UP_SCHEDULE = textwrap.dedent("""
        query CartPickUpSchedule($storeId: ID!) {
          cartPickUpSchedule(storeId: $storeId) {
            scheduleDates {
              date
              scheduleTimeRanges {
                id
                fromTime
                toTime
                price
                disabled
              }
            }
          }
        }
    """)

    SAVE_CART_DELIVERY_TYPE = textwrap.dedent("""
        mutation SaveCartDeliveryType(
          $storeId: ID!
          $deliveryType: CartDeliveryType!
          $addressId: ID
        ) {
          saveCartDeliveryType(
            storeId: $storeId
            deliveryType: $deliveryType
            addressId: $addressId
          ) {
            message
          }
        }
    """)

    SAVE_CART_DELIVERY_SCHEDULE = textwrap.dedent("""
        mutation SaveCartDeliverySchedule(
          $addressId: ID!
          $storeId: ID!
          $deliveryScheduleItemId: ID!
          $timeRangeId: ID!
          $receiverName: String
        ) {
          saveCartDeliverySchedule(
            addressId: $addressId
            storeId: $storeId
            deliveryScheduleItemId: $deliveryScheduleItemId
            timeRangeId: $timeRangeId
            receiverName: $receiverName
          ) {
            message
          }
        }
    """)

    SAVE_CART_PICK_UP_SCHEDULE = textwrap.dedent("""
        mutation SaveCartPickUpSchedule(
          $storeId: ID!
          $timeRangeId: ID!
          $receiverName: ID
        ) {
          saveCartPickUpSchedule(
            storeId: $storeId
            timeRangeId: $timeRangeId
            receiverName: $receiverName
          ) {
            message
          }
        }
    """)

    ALL_PAYMENT_METHODS = textwrap.dedent("""
        query AllPaymentMethods($storeId: ID!) {
          cartOnlinePaymentMethods(storeId: $storeId) {
            paymentMethods {
              id
              name
            }
            savedCards {
              id
            }
          }
          cartOfflinePaymentMethods(storeId: $storeId) {
            paymentMethods {
              id
              name
              acceptChange
            }
          }
        }
    """)

    SAVE_CART_OFFLINE_PAYMENT_METHOD = textwrap.dedent("""
        mutation SaveCartOfflinePaymentMethod(
          $storeId: ID!
          $paymentMethodId: ID!
          $changeFor: Float!
        ) {
          saveCartOfflinePaymentMethod(
            storeId: $storeId
            paymentMethodId: $paymentMethodId
            changeFor: $changeFor
          ) {
            message
          }
        }
    """)

    SAVE_CART_REMARKS = textwrap.dedent("""
        mutation SaveCartRemarks($storeId: ID!, $remarks: String!) {
          saveCartRemarks(storeId: $storeId, remarks: $remarks) {
            message
          }
        }
    """)

    CHECKOUT_CART = textwrap.dedent("""
        query CartV2($storeId: ID!) {
          cartV2(storeId: $storeId) {
            deliveryType
            paymentType
            uponDeliveryPaymentMethod
            onlinePaymentMethod
            changeFor
            scheduledDate
            initialScheduledTime
            finalScheduledTime
            deliveryScheduledTimeId
            pickUpScheduledTimeId
            receiverName
            remarks
            quantityOfItems
            subTotal
            shippingCost
            checkOutTotalValueWithShipping
            deliveryAddress {
              id
              street
              number
              complement
              neighborhood
              postalCode
            }
          }
        }
    """)

    CREATE_CART_ORDER = textwrap.dedent("""
        mutation CreateCartOrder(
          $storeId: ID!
          $sessionId: String!
          $card: CardInput
          $installments: Int
          $receiptDocumentNo: String
          $receiptAddress: String
          $tokenizedCard: TokenizedCardInput
          $paymentReservation: Boolean
          $alternativeLabel: Boolean
        ) {
          createCartOrder(
            storeId: $storeId
            sessionId: $sessionId
            card: $card
            installments: $installments
            receiptDocumentNo: $receiptDocumentNo
            receiptAddress: $receiptAddress
            tokenizedCard: $tokenizedCard
            paymentReservation: $paymentReservation
            alternativeLabel: $alternativeLabel
          ) {
            message
            orderId
          }
        }
    """)
