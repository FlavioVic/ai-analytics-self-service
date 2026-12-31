# Modelo: preço do jogo por plataforma (um jogo pode ter preços diferentes por plataforma)
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class ProductPlatformPrice(Base):
    __tablename__ = "product_platform_prices"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    platform_id = Column(Integer, ForeignKey("platforms.id"), nullable=False)
    price = Column(Float, nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=True)

    __table_args__ = (UniqueConstraint("product_id", "platform_id", name="uq_product_platform"),)

    product = relationship("Product", back_populates="platform_prices")
    platform = relationship("Platform", back_populates="product_prices")
