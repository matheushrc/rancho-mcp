# Sumário da documentação

<!-- markdownlint-disable-file MD013 -->

Gerado por `scripts/docs_sumario.py`; não edite à mão. Leia o trecho com Read (offset/limit).

## README.md — (sem título)


## docs/ARCHITECTURE.md — Arquitetura

- `1-72` Arquitetura
  - `8-21` Servidores
  - `23-42` Suporte por mercado no `rancho`
  - `44-56` Camadas
  - `58-64` Integração com cada mercado
  - `66-72` Modelos

## docs/KNOWN_PROBLEMS.md — Problemas conhecidos

- `1-5` Problemas conhecidos

## docs/PADRAO-DOCS.md — Padrão dos docs

- `1-77` Padrão dos docs
  - `7-25` Pastas e docs donos
  - `27-42` Estrutura de um arquivo
  - `44-52` Conteúdo
  - `54-62` Informação nova do autor
  - `64-77` Como incluir ou alterar algo

## docs/apis/brasao/README.md — Brasão Supermercados: API GraphQL

- `1-66` Brasão Supermercados: API GraphQL
  - `24-30` Endpoint
  - `32-39` Headers Obrigatórios
  - `41-54` IDs de Lojas
  - `56-66` Notas

## docs/apis/brasao/auth.md — Brasão: autenticação

- `1-53` Brasão: autenticação
  - `11-53` login (mutation)

## docs/apis/brasao/carrinho.md — Brasão: carrinho

- `1-323` Brasão: carrinho
  - `13-113` AddOrUpdateCartItem (mutation)
  - `115-284` Cart (query)
  - `286-323` SetCartItemRemarks (mutation)

## docs/apis/brasao/catalogo.md — Brasão: catálogo

- `1-282` Brasão: catálogo
  - `9-47` stores
  - `49-80` store
  - `82-137` ecommerceProducts
  - `139-151` ecommerceProduct
  - `153-234` Tipos
    - `159-179` Store
    - `181-209` EcommerceProduct
    - `211-222` StoreDepartment
    - `224-234` ProductSortByType (enum)
  - `236-282` Exemplos cURL
    - `240-249` Listar lojas
    - `251-260` Buscar produtos
    - `262-271` Listar departamentos
    - `273-282` Produtos por departamento

## docs/apis/brasao/checkout.md — Brasão: checkout

- `1-395` Brasão: checkout
  - `14-64` SaveCartDeliveryType (mutation)
  - `66-107` SaveCartPickUpSchedule (mutation)
  - `109-152` SaveCartOfflinePaymentMethod (mutation)
  - `154-194` CartPickUpSchedule (query)
  - `196-243` AllPaymentMethods (query)
  - `245-272` CartDeliveryTypes (query)
  - `274-305` SaveCartRemarks (mutation)
  - `307-382` CreateCartOrder (mutation)
  - `384-395` Configurações de Entrega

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

- `1-23` Brasão: fluxo de compra

## docs/apis/brasao/listas.md — Brasão: listas de compras

- `1-33` Brasão: listas de compras
  - `9-23` Operações
  - `25-33` Notas

## docs/apis/brasao/pedidos.md — Brasão: pedidos

- `1-49` Brasão: pedidos
  - `11-49` CancelOrder (mutation)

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
- `.github/agents/mercado.agent.md` — (sem título)
- `CLAUDE.md` — Diretrizes do repositório
- `docs/.old-docs/brasao-api/README.md` — Exploração da API do Brasão (arquivo)
- `docs/.old-docs/brasao-api/operacoes-supostas.md` — Operações supostas do Brasão (arquivo)
- `prompts/system.prompt.md` — (sem título)
