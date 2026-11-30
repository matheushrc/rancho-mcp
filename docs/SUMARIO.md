# Sumário da documentação

<!-- markdownlint-disable-file MD013 -->

Gerado por `scripts/docs_sumario.py`; não edite à mão. Leia o trecho com Read (offset/limit).

## README.md — rancho-mcp

- `1-37` rancho-mcp
  - `8-37` Uso em container

## apps/brasao-android/README.md — App Android do Brasão

- `1-32` App Android do Brasão
  - `7-11` APKs
  - `13-23` Scripts
  - `25-32` Versão nova do app

## docs/ARCHITECTURE.md — Arquitetura

- `1-187` Arquitetura
  - `8-24` Servidores
  - `26-100` Tools e suporte por mercado
  - `102-119` Transporte
  - `121-135` Autenticação
  - `137-146` Erros
  - `148-160` Camadas
  - `162-168` Integração com cada mercado
  - `170-187` Modelos

## docs/KNOWN_PROBLEMS.md — Problemas conhecidos

- `1-5` Problemas conhecidos

## docs/PADRAO-DOCS.md — Padrão dos docs

- `1-74` Padrão dos docs
  - `7-23` Pastas e docs donos
  - `25-39` Estrutura de um arquivo
  - `41-49` Conteúdo
  - `51-59` Informação nova do autor
  - `61-74` Como incluir ou alterar algo

## docs/apis/brasao/README.md — Brasão Supermercados: API GraphQL

- `1-65` Brasão Supermercados: API GraphQL
  - `23-29` Endpoint
  - `31-38` Headers Obrigatórios
  - `40-53` IDs de Lojas
  - `55-65` Notas

## docs/apis/brasao/auth.md — Brasão: autenticação

- `1-58` Brasão: autenticação
  - `16-58` login (mutation)

## docs/apis/brasao/carrinho.md — Brasão: carrinho

- `1-403` Brasão: carrinho
  - `16-119` AddOrUpdateCartItem (mutation)
  - `121-186` AddOrUpdateCartItemV2 (mutation)
  - `188-364` Cart (query)
  - `366-403` SetCartItemRemarks (mutation)

## docs/apis/brasao/catalogo.md — Brasão: catálogo

- `1-331` Brasão: catálogo
  - `9-47` stores
  - `49-80` store
  - `82-156` ecommerceProducts
  - `158-172` ecommerceProduct
  - `174-283` Tipos
    - `180-200` Store
    - `202-230` EcommerceProduct
    - `232-243` WholesalePrice
    - `245-258` ClubSale
    - `260-271` StoreDepartment
    - `273-283` ProductSortByType (enum)
  - `285-331` Exemplos cURL
    - `289-298` Listar lojas
    - `300-309` Buscar produtos
    - `311-320` Listar departamentos
    - `322-331` Produtos por departamento

## docs/apis/brasao/checkout.md — Brasão: checkout

- `1-650` Brasão: checkout
  - `20-74` SaveCartDeliveryType (mutation)
  - `76-121` SaveCartPickUpSchedule (mutation)
  - `123-170` SaveCartOfflinePaymentMethod (mutation)
  - `172-219` CartPickUpSchedule (query)
  - `221-287` AllPaymentMethods (query)
  - `289-325` CartDeliveryTypes (query)
  - `327-370` Addresses (query)
  - `372-436` DeliverySchedule (query)
  - `438-490` SaveCartDeliverySchedule (mutation)
  - `492-514` CartV2 (query)
  - `516-549` SaveCartRemarks (mutation)
  - `551-636` CreateCartOrder (mutation)
  - `638-650` Configurações de Entrega

## docs/apis/brasao/conteudo.md — Brasão: conteúdo do site

- `1-261` Brasão: conteúdo do site
  - `12-36` ecommerceFlyers
  - `38-62` recipes
  - `64-84` dynamicForms
  - `86-138` ecommercePages
  - `140-156` hasProductsOffersClub
  - `158-177` appTerms
  - `179-218` featuredLinks
  - `220-261` homeNotifications

## docs/apis/brasao/fluxo-compra.md — Brasão: fluxo de compra

- `1-84` Brasão: fluxo de compra

## docs/apis/brasao/listas.md — Brasão: listas de compras

- `1-33` Brasão: listas de compras
  - `9-23` Operações
  - `25-33` Notas

## docs/apis/brasao/pedidos.md — Brasão: pedidos

- `1-71` Brasão: pedidos
  - `11-21` Orders (query)
  - `23-31` OrderDetails (query)
  - `33-71` CancelOrder (mutation)

## docs/superpowers/plans/2026-11-30-preferencias.md — Preferências de compra pelo MCP: plano de implementação

- `1-293` Preferências de compra pelo MCP: plano de implementação
  - `19-38` Global Constraints
  - `40-293` Review Focus
    - `55-72` Task 1: pytest no grupo dev
    - `74-187` Task 2: módulo de preferências
    - `189-262` Task 3: tools e instruções nos dois servidores
    - `264-293` Task 4: container e docs

## docs/superpowers/specs/2026-11-30-preferencias-design.md — Preferências de compra pelo MCP: design

- `1-91` Preferências de compra pelo MCP: design
  - `7-19` Intenção
  - `21-29` Objetivos
  - `31-37` Não objetivos
  - `39-45` Anti-objetivos
  - `47-58` Abordagens
  - `60-82` Decidido
  - `84-91` Fica com o implementador

## GraphQL

### docs/apis/brasao/operacoes-app.graphql

- `L12` mutation AcceptGameOptin
- `L18` mutation AcceptRaffleOptin
- `L24` mutation ActivateAllUserSales
- `L32` mutation ActivateBenefit
- `L41` mutation ActivateSale
- `L45` mutation ActivateUserCashback
- `L52` mutation AddBenefitToWallet
- `L62` mutation AddComboToCart
- `L68` mutation AddItemToClubShoppingLists
- `L77` mutation AddOrUpdateCartItem
- `L101` mutation AddOrUpdateCartItemV2
- `L111` mutation AddOrderItemsToCart
- `L140` mutation AddRecipeToCart
- `L146` mutation AddShoppingListToCart
- `L152` mutation AddUserPushToken
- `L158` query Addresses
- `L185` query AllPaymentMethods
- `L213` mutation AppActivateVoucher
- `L219` query AppActiveVoucher
- `L225` mutation AppAnswerSingleQuestion
- `L229` mutation AppCancelActiveVoucher
- `L235` query AppCommunities
- `L245` query AppCommunity
- `L251` query AppCommunityPosts
- `L257` mutation AppCompleteSurvey
- `L261` query AppCurrentPoints
- `L272` query AppDynamicConsumerAttributes
- `L283` query AppGameDetails
- `L302` mutation AppGeocode
- `L339` query AppGetSurveyPublicDetails
- `L351` query AppHighlightedOffer
- `L361` query AppListGamePrizes
- `L379` query AppMenuButtons
- `L405` query AppPoints
- `L417` query AppPointsHistory
- `L433` query AppSaleDetails
- `L504` query AppSales
- `L542` query AppSalesHome
- `L562` query AppTerms
- `L571` query AppVoucher
- `L577` query AppVouchers
- `L583` mutation ApplyCartCoupon
- `L590` query AvailableGeneralAppSales
- `L602` query AvailablePersonalizedAppSales
- `L614` query BenefitInWallet
- `L638` mutation CancelOrder
- `L644` query Carousels
- `L659` query Cart
- `L751` query CartDeliveryTypes
- `L761` query CartPickUpSchedule
- `L776` query CartV2
- `L869` query CashbackExpirations
- `L880` query CashbackHistory
- `L892` mutation ChallengeCaptcha
- `L898` mutation ChangeCartStore
- `L904` mutation ChangePassword
- `L910` query CheckConsumerHasLoginAndPassword
- `L922` query CheckUpdate
- `L929` query CheckUserHasPendingActivatableSales
- `L936` mutation CheckUserHasWin
- `L949` query ClubBanners
- `L960` query ClubShoppingList
- `L972` query ClubShoppingLists
- `L984` query Combo
- `L997` query Combos
- `L1014` query CommunityHistory
- `L1031` query CommunityProducts
- `L1043` query Company
- `L1076` query CompanyContacts
- `L1084` query Configuration
- `L1265` mutation ConfirmPasswordRecover
- `L1275` mutation ConfirmSmsPasswordRecover
- `L1285` query CouponStatus
- `L1293` mutation CreateAddress
- `L1321` mutation CreateCartOrder
- `L1341` mutation CreateClubShoppingList
- `L1353` mutation CreateConsumerDeleteRequest
- `L1359` mutation CreateShoppingList
- `L1366` mutation CreateUser
- `L1416` query CurrentFlyer
- `L1423` mutation DeleteClubShoppingList
- `L1429` mutation DeleteConsumerAddress
- `L1435` mutation DeleteShoppingList
- `L1441` mutation DeleteShoppingListItems
- `L1447` query DeliverySchedule
- `L1477` query DeliverySimulation
- `L1492` query Departments
- `L1501` query DynamicProductsCarousel
- `L1514` query EcommerceBanners
- `L1535` query Economizometer
- `L1544` query EconomizometerItems
- `L1562` query EconomizometerPurchases
- `L1572` mutation EmptyCart
- `L1578` mutation FetchCustomUrl
- `L1582` mutation FetchCustomUrlWithCookies
- `L1589` query FirstWalletBenefit
- `L1604` query GameExtraShotsProducts
- `L1621` query GetAllStores
- `L1632` query GetDepartments
- `L1648` query GetInstallDate
- `L1652` query GetLastReviewDate
- `L1656` query GetRaffleById
- `L1662` query GetRecentAndOngoingRaffles
- `L1675` query GetUnits
- `L1681` query GetUserCashback
- `L1694` query GetUserCashbackHome
- `L1701` query GetUserLuckyNumber
- `L1709` query HomeEconomizometer
- `L1715` query HomeNotifications
- `L1731` mutation InactivateUserCashback
- `L1738` query LastPurchasedStore
- `L1750` query LastSurveyByUser
- `L1763` query ListCalendarHistory
- `L1784` query ListGameCampaigns
- `L1798` query ListQuestionsBySurvey
- `L1820` mutation Login
- `L1870` mutation LoginWithGoogle
- `L1920` mutation Logout
- `L1926` query LoyaltyCard
- `L1932` mutation MarkAllPushMessagesAsRead
- `L1938` query Me
- `L1981` query NotesFooter
- `L1988` query OfferScheduleBanner
- `L1995` query OrderDetails
- `L2077` query Orders
- `L2121` query PasswordRecoveryChannels
- `L2128` query PendingOrderReview
- `L2136` query ProductDetails
- `L2142` query Products
- `L2172` query PushMessages
- `L2189` query RaffleProductGroupProducts
- `L2205` query RaffleProducts
- `L2217` query RaffleProductsGroups
- `L2227` query ReadEcommerceStoreById
- `L2233` query ReadUnitById
- `L2239` query RecipeDetails
- `L2257` query Recipes
- `L2273` mutation RefreshAccessToken
- `L2283` mutation RemoveCartCoupon
- `L2289` mutation RemoveCartInvalidItems
- `L2295` mutation RemoveCartItem
- `L2302` mutation RemoveConsumerCard
- `L2308` mutation RequestEmailPasswordRecover
- `L2319` mutation RequestSmsPasswordRecover
- `L2330` mutation ResendSignUpConfirmationApp
- `L2337` query RetailerFlags
- `L2346` mutation ReviewOrder
- `L2352` mutation SaveCartDeliverySchedule
- `L2364` mutation SaveCartDeliveryType
- `L2380` mutation SaveCartOfflinePaymentMethod
- `L2390` mutation SaveCartOnlinePaymentMethod
- `L2399` mutation SaveCartPickUpSchedule
- `L2409` mutation SaveCartRegion
- `L2415` mutation SaveCartRemarks
- `L2421` mutation SendEmailToDPO
- `L2435` mutation SendEmailToTheCompany
- `L2451` mutation SetCartItemRemarks
- `L2457` query ShoppingListDetails
- `L2475` query ShoppingLists
- `L2486` query ShowcaseCarousels
- `L2500` query ShowcaseDepartments
- `L2506` query ShowcaseEcommerceCombo
- `L2529` query ShowcaseEcommerceCombos
- `L2551` query ShowcaseGroupProductsSale
- `L2568` query ShowcaseProductDetails
- `L2578` query ShowcaseProducts
- `L2609` query ShowcaseRecipeDetails
- `L2637` query ShowcaseRecipes
- `L2653` query ShowcaseSimilarProducts
- `L2666` query SimilarProducts
- `L2674` query SocialMedia
- `L2686` query Store
- `L2692` query StoresList
- `L2699` mutation SyncItemToShoppingLists
- `L2709` mutation ToggleAcceptSimilarProduct
- `L2715` mutation TrackUser
- `L2723` mutation TrackUserClick
- `L2731` query Tutorial
- `L2740` mutation UpdateClubShoppingList
- `L2756` mutation UpdateConsumer
- `L2800` mutation UpdateConsumerAddress
- `L2806` mutation UpdateFavoriteStatus
- `L2813` mutation UpdateShoppingList
- `L2819` mutation UpdateShoppingListItems
- `L2833` query UserCommunityMemberships
- `L2848` query UserGamePrize
- `L2864` query UserWonGamePrizes
- `L2909` mutation ValidateCard
- `L2916` mutation ValidatePasswordRecoverToken
- `L2922` mutation ValidateSmsPasswordRecover
- `L2928` query WalletBenefits
- `L2944` fragment ActionFragment on ActionUnion
- `L3009` fragment AppCommunityDetailFragment on AppCommunityDetail
- `L3079` fragment AppCommunityPostFragment on AppCommunityPost
- `L3092` fragment AppSaleFragment on AppSale
- `L3157` fragment AppStoreFragment on AppStore
- `L3225` fragment ComboItemFragment on ComboItem
- `L3273` fragment CompleteProductFragment on EcommerceProduct
- `L3318` fragment CompleteProductShowcaseFragment on ProductShowcase
- `L3367` fragment CouponFragment on WalletBenefit
- `L3384` fragment DepartmentFragment on StoreDepartment
- `L3397` fragment DepartmentShowcaseFragment on ShowcaseDepartment
- `L3410` fragment DynamicAtributeFragment on AppDynamicConsumerAttributeConfiguration
- `L3421` fragment FlyerFragment on CurrentFlyer
- `L3430` fragment HighlightFragment on AppHighlightedOffer
- `L3438` fragment MinProductFragment on EcommerceProduct
- `L3479` fragment MinProductShowcaseFragment on ProductShowcase
- `L3521` fragment NewCartItem on CartItem
- `L3540` fragment PurchaseFragment on EconomizometerPurchase
- `L3554` fragment RaffleFragment on Raffle
- `L3596` fragment RaffleProductGroupFragment on RaffleProductGroup
- `L3609` fragment RecipeItemFragment on RecipeItem
- `L3657` fragment ShowcaseProductOfferFragment on ShowcaseProductOffer
- `L3685` fragment StoreFragment on Store
- `L3743` fragment UnitFragment on Unit
- `L3767` fragment VoucherFragment on ConsumerVoucher

## Fora do escopo

- `.claude/agents/claude-code-fixer.md` — Corretor
- `.claude/agents/claude-code-implementer.md` — Implementador
- `.claude/agents/claude-code-reviewer.md` — Revisor
- `.claude/agents/claude-docs-auditor.md` — Auditor de docs
- `.claude/agents/claude-docs-reviewer.md` — Revisor de docs
- `.claude/agents/claude-docs-writer.md` — Documentador
- `CLAUDE.md` — Diretrizes do repositório
