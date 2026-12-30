# Conexão PostgreSQL, sessão e base declarativa; imports dos models para create_all
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from .config import settings

engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

import app.models.category  # noqa: E402, F401 — registra tabelas para create_all
import app.models.customer  # noqa: E402, F401
import app.models.customer_segment  # noqa: E402, F401
import app.models.order  # noqa: E402, F401
import app.models.order_item  # noqa: E402, F401
import app.models.platform  # noqa: E402, F401
import app.models.product  # noqa: E402, F401
import app.models.product_platform_price  # noqa: E402, F401


# Generator de sessão: injetado nas rotas via Depends(get_db)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Cria todas as tabelas no banco (fallback quando não se usa Alembic)
def create_tables():
    Base.metadata.create_all(bind=engine)
