# Modelo: plataforma de venda (PC/Steam, PlayStation, Xbox, Nintendo, etc.)
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.core.database import Base


class Platform(Base):
    __tablename__ = "platforms"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False, unique=True)

    product_prices = relationship("ProductPlatformPrice", back_populates="platform")
    order_items = relationship("OrderItem", back_populates="platform")

