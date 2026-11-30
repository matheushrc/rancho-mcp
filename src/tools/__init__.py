from src.tools import brasao, rancho
from src.tools.instructions import BRASAO_INSTRUCTIONS, RANCHO_INSTRUCTIONS

# Tools do servidor `brasao`, na ordem de registro
BRASAO_TOOLS = [
    brasao.list_stores,
    brasao.search_products,
    brasao.list_departments,
    brasao.get_cart,
    brasao.add_to_cart,
    brasao.set_item_remark,
    brasao.list_orders,
    brasao.get_order,
    brasao.list_shopping_lists,
    brasao.get_shopping_list,
    brasao.create_shopping_list,
    brasao.add_to_shopping_list,
    brasao.remove_from_shopping_list,
]

# Tools do servidor `rancho`, na ordem de registro
RANCHO_TOOLS = [
    rancho.search_products,
    rancho.calculate_ratio,
    rancho.list_stores,
    rancho.list_departments,
    rancho.get_cart,
    rancho.add_to_cart,
    rancho.set_item_remark,
    rancho.list_orders,
    rancho.get_order,
    rancho.list_shopping_lists,
    rancho.get_shopping_list,
    rancho.create_shopping_list,
    rancho.add_to_shopping_list,
    rancho.remove_from_shopping_list,
]

__all__ = ["BRASAO_INSTRUCTIONS", "BRASAO_TOOLS", "RANCHO_INSTRUCTIONS", "RANCHO_TOOLS"]
