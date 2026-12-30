import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import routes_query, routes_segments, routes_sync
from app.core.config import settings
from app.core.database import create_tables, engine
from app.core.logger import log
from app.core.readonly_role import ensure_readonly_role

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ---------------------------------------------------------------------------
# Middleware
# ---------------------------------------------------------------------------

_origins = [o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    start = time.monotonic()
    response = await call_next(request)
    duration_ms = (time.monotonic() - start) * 1000
    log.info(
        "{} {} → {} ({:.1f}ms)",
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )
    return response


# ---------------------------------------------------------------------------
# Global error handler — catches any unhandled exception so we never leak
# internal stack traces to the client.
# ---------------------------------------------------------------------------


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    log.error("Erro não tratado em {} {}: {}", request.method, request.url.path, exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Erro interno do servidor."},
    )


# ---------------------------------------------------------------------------
# Lifecycle
# ---------------------------------------------------------------------------


@app.on_event("startup")
def on_startup() -> None:
    log.info("Iniciando {}...", settings.APP_NAME)
    create_tables()
    ensure_readonly_role(engine)
    log.info("Aplicação pronta.")


# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------

app.include_router(routes_query.router, prefix=settings.API_V1_STR, tags=["Query"])
app.include_router(routes_segments.router, prefix=settings.API_V1_STR, tags=["Segments"])
app.include_router(routes_sync.router, prefix=settings.API_V1_STR, tags=["Sync"])


# ---------------------------------------------------------------------------
# Root endpoints
# ---------------------------------------------------------------------------


@app.get("/", include_in_schema=False)
def read_root() -> dict:
    return {"message": f"Bem-vindo à {settings.APP_NAME}"}


@app.get("/health", tags=["Health"])
def health() -> dict:
    return {"status": "ok"}
