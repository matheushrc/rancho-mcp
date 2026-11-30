"""Instruções de uso dos servidores MCP, enviadas ao cliente na inicialização.

O texto entra no contexto de toda conversa: só regras gerais de uso das tools. O detalhe de cada
tool fica na docstring dela. Os dois servidores partilham a base; o `rancho` acrescenta o que
depende do parâmetro `supermarket`.
"""

_BUSCA = """\
Busca de produtos:
- Busque um produto por vez; não junte vários itens numa chamada.
- Use só palavras que estejam no nome do produto: cada palavra de 3+ letras do termo precisa \
aparecer no nome. Um adjetivo ou marca a mais (como "congelado") faz a busca devolver a lista \
sem filtro, com produtos sem relação. Acentos e medidas não atrapalham.
- Se o usuário der opções de tamanho, faça uma busca por variação ("queijo 300 ou 400 g" vira \
"queijo 300" e "queijo 400"): o número não filtra, só ajuda a ordem.
- Comece pelo tipo do produto e acrescente palavras. Se os nomes não baterem com o pedido, \
tire marca, adjetivos e peso.
- Use o nome do catálogo: bolacha é biscoito, sabão em pó é detergente em pó, papel sanitário é \
papel higiênico, farinha de tapioca é tapioca. Não conclua que o produto não existe sem ter \
tentado.
- Procure outros tamanhos do mesmo produto e compare o preço por unidade{comparacao}. Antes, \
converta as quantidades para a mesma unidade (1 KG = 1000 G, 1 LT = 1000 ML).
- Confira o nome e o `department` antes de escolher e não confie no topo de uma busca ordenada \
por preço.
"""

_RESPOSTA = """\
Resposta:
- Apresente os produtos numa tabela markdown com as colunas \
`| Produto | Quantidade | Marca | Preço | Preço/Unidade | Link |` e indique a opção mais \
vantajosa quando houver.
- Compare e mostre na coluna `Preço` o preço efetivo (`effective_price`). Quando houver \
`wholesale`, indique o preço de atacado e a quantidade mínima, e use-o no lugar do \
`effective_price` (na comparação e no Preço/Unidade) quando a quantidade pedida alcançar o mínimo.
"""

_CARRINHO = """\
Carrinho e listas:
- `add_to_cart` e `set_item_remark` mexem no carrinho real: peça confirmação ao usuário antes de \
chamá-las. `add_to_cart` e `set_item_remark` não enviam o pedido; só `create_order` envia.
- `create_shopping_list`, `add_to_shopping_list` e `remove_from_shopping_list` mexem nas listas \
reais da conta: peça confirmação ao usuário antes de chamá-las, como no carrinho.

Fechar a compra (só pagamento na entrega ou retirada; pagamento online não é suportado):
- Fluxo: `list_addresses`, `get_delivery_options`, `set_delivery`, `list_payment_methods`, \
`set_payment`, `set_order_remarks` (opcional), `get_checkout_summary` e, por fim, `create_order`.
- `set_delivery`, `set_payment` e `set_order_remarks` alteram o carrinho real: peça confirmação \
antes de chamá-las.
- Retirada: se `get_delivery_options` não trouxer as faixas (`pickup_note`), chame `set_delivery` \
com `delivery_type="pickup"` e sem `time_range_id`; ela grava o tipo e devolve as faixas. Depois \
chame de novo com o `time_range_id` escolhido. Na entrega o `time_range_id` é obrigatório.
- `create_order` envia o pedido de verdade e não tem volta pela API. Só a chame depois de mostrar \
o resumo (`get_checkout_summary`) e de o usuário confirmar explicitamente o pedido e o total, e \
passe esse total em `expected_total`. Nunca a use para testar. Se a resposta se perder, confira \
`list_orders` antes de tentar de novo.
"""

BRASAO_INSTRUCTIONS = _BUSCA.format(comparacao="") + "\n" + _RESPOSTA + "\n" + _CARRINHO

RANCHO_INSTRUCTIONS = (
    "Informe o mercado no parâmetro `supermarket` das tools que o pedem.\n\n"
    + _BUSCA.format(comparacao=" com `calculate_ratio`, quando os tamanhos diferirem")
    + "\n"
    + _RESPOSTA
    + "\n"
    + _CARRINHO
)
