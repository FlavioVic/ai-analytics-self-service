# Exporta módulos para "from app.models import category, platform, ..."
from . import category
from . import customer
from . import customer_segment
from . import product
from . import platform
from . import product_platform_price
from . import order
from . import order_item

__all__ = [
    "category",
    "customer",
    "customer_segment",
    "product",
    "platform",
    "product_platform_price",
    "order",
    "order_item",
]
