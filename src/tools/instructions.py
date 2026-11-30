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
"""

_CARRINHO = """\
Carrinho e listas:
- `add_to_cart` e `set_item_remark` mexem no carrinho real: peça confirmação ao usuário antes de \
chamá-las. Estas tools não enviam o pedido.
- `create_shopping_list`, `add_to_shopping_list` e `remove_from_shopping_list` mexem nas listas \
reais da conta: peça confirmação ao usuário antes de chamá-las, como no carrinho.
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
