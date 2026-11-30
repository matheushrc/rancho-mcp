# Brasão: fluxo de compra

Ordem das operações para montar e fechar um pedido. A ordem é inferência a partir dos nomes das
operações capturadas e das suas descrições; não foi refeita de ponta a ponta. Os detalhes de cada
operação ficam no arquivo indicado.

1. Login: `login` ([auth.md](auth.md)).
2. Itens: `AddOrUpdateCartItemV2` (ou `AddOrUpdateCartItem`, só com quantidade inteira), e
   `SetCartItemRemarks` para observação por item ([carrinho.md](carrinho.md)).
3. Conferência: `Cart` ([carrinho.md](carrinho.md)).
4. Entrega ou retirada: `CartDeliveryTypes` e `SaveCartDeliveryType`
   ([checkout.md](checkout.md)).
5. Horário de retirada: `CartPickUpSchedule` e `SaveCartPickUpSchedule`
   ([checkout.md](checkout.md)).
6. Pagamento: `AllPaymentMethods` e `SaveCartOfflinePaymentMethod` ([checkout.md](checkout.md)).
7. Observação do pedido (opcional): `SaveCartRemarks` ([checkout.md](checkout.md)).
8. Finalização: `CreateCartOrder`, que envia o pedido de verdade ([checkout.md](checkout.md)).

`CancelOrder` não cancela com o usuário cliente ([pedidos.md](pedidos.md)): o passo 8 não tem volta.

O MCP hoje cobre os passos 1 a 3 (`login`, `add_to_cart`, `set_item_remark` e `get_cart`).

---
