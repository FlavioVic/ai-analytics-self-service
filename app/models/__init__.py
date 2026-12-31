# Exporta módulos para "from app.models import category, platform, ..."
from . import (
    category,
    customer,
    customer_segment,
    order,
    order_item,
    platform,
    product,
    product_platform_price,
)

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
