# Cria (ou atualiza) o papel do Postgres que só pode ler as tabelas do schema public.
import re

from sqlalchemy import text
from sqlalchemy.engine import Engine

from app.core.config import settings
from app.core.logger import log

_ROLE_NAME = re.compile(r"^[a-z_][a-z0-9_]{0,62}$")


def ensure_readonly_role(engine: Engine, role: str | None = None) -> None:
    """
    Garante um papel NOLOGIN com SELECT em todas as tabelas de public.

    O executor troca para esse papel (SET LOCAL ROLE) antes de rodar o SQL da
    IA, então mesmo um SQL que passe pelo validador não consegue escrever,
    ler arquivos do servidor nem chamar funções reservadas a superusuário.
    """
    role = settings.SQL_READONLY_ROLE if role is None else role
    if not role:
        return
    if not _ROLE_NAME.match(role):
        raise ValueError(f"Nome de papel inválido: {role!r}")

    try:
        _create_or_update(engine, role)
    except Exception as exc:  # noqa: BLE001 — erro claro na subida em vez de falha a cada consulta
        log.error(
            "Não foi possível preparar o papel somente leitura {!r}: {}. "
            "O usuário do banco precisa de CREATEROLE, ou defina SQL_READONLY_ROLE vazio.",
            role,
            exc,
        )
        raise
    log.info("Papel somente leitura pronto: {}", role)


def _create_or_update(engine: Engine, role: str) -> None:
    with engine.begin() as conn:
        exists = conn.execute(
            text("SELECT 1 FROM pg_roles WHERE rolname = :r"), {"r": role}
        ).scalar()
        if not exists:
            conn.execute(text(f'CREATE ROLE "{role}" NOLOGIN'))
        conn.execute(text(f'GRANT USAGE ON SCHEMA public TO "{role}"'))
        conn.execute(text(f'GRANT SELECT ON ALL TABLES IN SCHEMA public TO "{role}"'))
        conn.execute(
            text(f'ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO "{role}"')
        )
        # O usuário da aplicação precisa poder assumir o papel.
        conn.execute(text(f'GRANT "{role}" TO CURRENT_USER'))
