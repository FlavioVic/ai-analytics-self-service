# Modelo: produto (jogo); category = gênero; price = preço base
from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    price = Column(Float, nullable=False)  # preço base/referência
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)  # gênero; null = não classificado
    steam_appid = Column(Integer, unique=True, nullable=True, index=True)  # ID do app na Steam (quando sincronizado)
    release_date = Column(Date, nullable=True, index=True)  # data de lançamento do jogo
    release_year = Column(Integer, nullable=True, index=True)  # ano de lançamento (para filtros "jogos de 2024")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)

    category = relationship("Category", back_populates="products")
    order_items = relationship("OrderItem", back_populates="product")
    platform_prices = relationship("ProductPlatformPrice", back_populates="product")
