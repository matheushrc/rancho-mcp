from src.tools import brasao, rancho

# Tools do servidor `brasao`, na ordem de registro
BRASAO_TOOLS = [
    brasao.list_stores,
    brasao.search_products,
    brasao.list_departments,
    brasao.get_cart,
    brasao.add_to_cart,
    brasao.set_item_remark,
    brasao.login,
]

# Tools do servidor `rancho`, na ordem de registro
RANCHO_TOOLS = [
    rancho.search_products,
    rancho.calculate_ratio,
    rancho.list_stores,
    rancho.list_departments,
    rancho.login,
    rancho.get_cart,
    rancho.add_to_cart,
    rancho.set_item_remark,
]

__all__ = ["BRASAO_TOOLS", "RANCHO_TOOLS"]
