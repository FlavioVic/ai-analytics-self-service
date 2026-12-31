# Modelo: cliente (segment_id opcional; region/city para análises geográficas)
from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    birth_date = Column(Date, nullable=False)
    segment_id = Column(Integer, ForeignKey("customer_segments.id"))
    region = Column(String(100), nullable=True, index=True)  # Sul, Sudeste, Nordeste, Norte, Centro-Oeste
    city = Column(String(100), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)

    orders = relationship("Order", back_populates="customer")
    segment = relationship("CustomerSegment", back_populates="customers")
