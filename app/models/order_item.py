# Modelo: item do pedido (produto, plataforma, quantidade, preço no momento, desconto)
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    platform_id = Column(Integer, ForeignKey("platforms.id"), nullable=True)  # plataforma da compra
    quantity = Column(Integer, nullable=False)
    price_at_time_of_purchase = Column(Float, nullable=False)
    discount_percent = Column(Float, nullable=False, default=0)  # desconto aplicado (0-100)
    item_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)  # data do item

    order = relationship("Order", back_populates="order_items")
    product = relationship("Product", back_populates="order_items")
    platform = relationship("Platform", back_populates="order_items")
