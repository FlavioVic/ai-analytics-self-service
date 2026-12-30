# Modelo: pedido (status completed/cancelled/refunded; payment_method; total_amount)
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    order_date = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String(50), nullable=False, default="completed", index=True)  # completed, cancelled, refunded
    payment_method = Column(String(50), nullable=True, index=True)  # pix, cartao_credito, boleto, carteira
    total_amount = Column(Float, nullable=True)  # soma dos itens (para análises rápidas)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=True)

    customer = relationship("Customer", back_populates="orders")
    order_items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
