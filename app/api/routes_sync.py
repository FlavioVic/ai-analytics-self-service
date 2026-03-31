# Rotas de sync (Steam → products)
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.steam_sync import sync_steam_to_products

router = APIRouter()


# Sincroniza jogos da Steam para products; opcional ?limit=N; novos entram com gênero Outros e preço 0
@router.post("/sync/steam")
def sync_steam(limit: int | None = None, db: Session = Depends(get_db)):
    return sync_steam_to_products(db, limit=limit)
