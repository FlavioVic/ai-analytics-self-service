# Cliente Steam Web API (GetAppList). Troque a fonte (Steam, etc.) e a IA continua respondendo no mesmo formato.
import httpx

from app.core.config import settings
from app.core.logger import log

# ISteamApps v2 retorna 404; usar v0001 ou IStoreService (com API key)
STEAM_APPS_V1 = "https://api.steampowered.com/ISteamApps/GetAppList/v0001/"
STEAM_STORE_APP_LIST = "https://api.steampowered.com/IStoreService/GetAppList/v0001/"


# Busca lista de apps na Steam (v0001 ou IStoreService); retorna [{"appid", "name"}]; limit opcional
def fetch_app_list(limit: int | None = None) -> list[dict]:
    headers = {"User-Agent": "AI-Analytics-Self-Service/1.0"}
    apps: list[dict] = []

    # 1) Tenta ISteamApps v0001 (formato applist.apps)
    try:
        with httpx.Client(timeout=60.0) as client:
            resp = client.get(STEAM_APPS_V1, headers=headers)
            if resp.status_code == 200:
                data = resp.json()
                apps = data.get("applist", {}).get("apps", [])
    except Exception as e:
        log.warning("ISteamApps GetAppList v0001 falhou: {}", str(e))

    # 2) Se vazio, tenta IStoreService (exige STEAM_API_KEY)
    if not apps and settings.STEAM_API_KEY:
        try:
            with httpx.Client(timeout=60.0) as client:
                resp = client.get(
                    STEAM_STORE_APP_LIST,
                    headers=headers,
                    params={"key": settings.STEAM_API_KEY, "include_dlc": 0},
                )
                if resp.status_code == 200:
                    data = resp.json()
                    apps = data.get("response", {}).get("apps", [])
        except Exception as e:
            log.warning("IStoreService GetAppList falhou: {}", str(e))

    if not apps:
        log.error(
            "Nenhuma lista de apps obtida. Confira STEAM_API_KEY para IStoreService."
        )
        return []

    # Normaliza: ambas APIs usam appid e name
    apps = [
        {"appid": a.get("appid"), "name": (a.get("name") or "").strip()}
        for a in apps
        if a.get("appid") and (a.get("name") or "").strip()
    ]
    if limit:
        apps = apps[:limit]
    log.info("Steam API: {} apps obtidos", len(apps))
    return apps
