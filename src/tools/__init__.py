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
    brasao.list_addresses,
    brasao.get_delivery_options,
    brasao.set_delivery,
    brasao.list_payment_methods,
    brasao.set_payment,
    brasao.set_order_remarks,
    brasao.get_checkout_summary,
    brasao.create_order,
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
    rancho.list_addresses,
    rancho.get_delivery_options,
    rancho.set_delivery,
    rancho.list_payment_methods,
    rancho.set_payment,
    rancho.set_order_remarks,
    rancho.get_checkout_summary,
    rancho.create_order,
]

__all__ = ["BRASAO_INSTRUCTIONS", "BRASAO_TOOLS", "RANCHO_INSTRUCTIONS", "RANCHO_TOOLS"]
