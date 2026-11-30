# Brasão: fluxo de compra

Ordem das operações para montar e fechar um pedido. Os detalhes de cada operação ficam no arquivo
indicado.

Estados do carrinho e as operações que levam de um a outro. As transições de volta estão no
parágrafo abaixo do diagrama.

```mermaid
stateDiagram-v2
    direction LR

    state "Carrinho vazio" as Vazio
    state "Carrinho com itens" as Itens
    state "Entrega definida" as Entrega
    state "Retirada definida" as Retirada
    state "Horário definido" as Horario
    state "Pagamento definido" as Pagamento
    state "Observação definida" as Obs
    state "Pedido enviado" as Enviado

    [*] --> Vazio
    Vazio --> Itens: AddOrUpdateCartItemV2
    Itens --> Vazio: AddOrUpdateCartItemV2 quantity 0 no último item

    Itens --> Entrega: SaveCartDeliveryType DELIVERY + addressId
    Itens --> Retirada: SaveCartDeliveryType PICK_UP

    Entrega --> Horario: DeliverySchedule e SaveCartDeliverySchedule
    Retirada --> Horario: CartPickUpSchedule e SaveCartPickUpSchedule

    Horario --> Pagamento: AllPaymentMethods e SaveCartOfflinePaymentMethod
    Pagamento --> Obs: SaveCartRemarks opcional

    Pagamento --> Enviado: CreateCartOrder
    Obs --> Enviado: CreateCartOrder
    Enviado --> [*]

    Horario --> Itens: refazer tipo ou endereço
    Pagamento --> Horario: refazer horário
    Pagamento --> Pagamento: trocar o método
    Obs --> Obs: trocar a observação

    note right of Retirada
        inferência: não executado com token
    end note
    note left of Horario
        voltas: inferência, exceto troca de endereço
    end note
    note right of Enviado
        estado final, sem volta pela API
        o carrinho fica vazio
    end note
```

Antes do `CreateCartOrder`, os passos de tipo, horário, pagamento e observação podem ser refeitos.
A troca do endereço de entrega (outro `addressId` em `SaveCartDeliveryType`, `DeliverySchedule` e
`SaveCartDeliverySchedule`) é feita assim. Que o tipo, o horário, o método de pagamento e a
observação possam ser refeitos é inferência, e nenhuma dessas repetições foi executada com token.

1. Login: `login` ([auth.md](auth.md)).
2. Itens: `AddOrUpdateCartItemV2` (ou `AddOrUpdateCartItem`, só com quantidade inteira), e
   `SetCartItemRemarks` para observação por item ([carrinho.md](carrinho.md)).
3. Conferência: `Cart` ([carrinho.md](carrinho.md)) e `CartV2`, com o estado do checkout
   ([checkout.md](checkout.md#cartv2-query)).
4. Endereço e tipos de entrega: `Addresses` e `CartDeliveryTypes` ([checkout.md](checkout.md)).
5. Entrega ou retirada, e horário:
   - Entrega: `SaveCartDeliveryType` (`DELIVERY` e `addressId`) → `DeliverySchedule` →
     `SaveCartDeliverySchedule` ([checkout.md](checkout.md)).
   - Retirada (inferência: ver [`CartPickUpSchedule`](checkout.md#cartpickupschedule-query);
     `SaveCartPickUpSchedule` não foi executada): `SaveCartDeliveryType` (`PICK_UP`) → `CartPickUpSchedule` →
     `SaveCartPickUpSchedule` ([checkout.md](checkout.md)).
6. Pagamento: `AllPaymentMethods` e `SaveCartOfflinePaymentMethod` ([checkout.md](checkout.md)).
7. Observação do pedido (opcional): `SaveCartRemarks` ([checkout.md](checkout.md)).
8. Finalização: `CreateCartOrder`, que envia o pedido de verdade ([checkout.md](checkout.md)).

`CancelOrder` não cancela com o usuário cliente ([pedidos.md](pedidos.md)): o passo 8 não tem volta.

No ramo de entrega, `SaveCartDeliveryType` → `DeliverySchedule` → `SaveCartDeliverySchedule` →
`AllPaymentMethods` → `SaveCartOfflinePaymentMethod` → `CreateCartOrder` foram executadas com
token nessa ordem (loja 1; fonte: consulta e autor, 30/11/2026). `SaveCartRemarks` e o ramo de
retirada não foram executados.

---
