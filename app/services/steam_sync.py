from sqlalchemy.orm import Session

from app.core.logger import log
from app.infrastructure.steam_client import fetch_app_list
from app.models import category, product


def sync_steam_to_products(db: Session, limit: int | None = None) -> dict:
    """
    Fetches the Steam app list and inserts any new games as Products.

    Games imported from Steam have price=0 and an unclassified category
    ("Outros") because the Steam GetAppList API does not return genres —
    that would require individual per-app requests.
    """
    apps = fetch_app_list(limit=limit)
    if not apps:
        return {
            "synced": 0,
            "created": 0,
            "skipped": 0,
            "message": "Nenhum app obtido da Steam. Verifique STEAM_API_KEY.",
        }

    outros = db.query(category.Category).filter(category.Category.name == "Outros").first()
    if not outros:
        outros = category.Category(name="Outros")
        db.add(outros)
        db.flush()
    outros_id = outros.id

    existing_appids = {
        r[0]
        for r in db.query(product.Product.steam_appid)
        .filter(product.Product.steam_appid.isnot(None))
        .all()
    }

    created = 0
    skipped = 0
    for app in apps:
        appid = app.get("appid")
        name = (app.get("name") or "").strip()
        if not appid or not name or appid in existing_appids:
            skipped += 1
            continue

        db.add(
            product.Product(
                name=name[:500],
                price=0.0,
                category_id=outros_id,
                steam_appid=appid,
            )
        )
        existing_appids.add(appid)
        created += 1

    db.commit()
    log.info("Steam sync concluído: {} criados, {} ignorados.", created, skipped)
    return {"synced": len(apps), "created": created, "skipped": skipped}
