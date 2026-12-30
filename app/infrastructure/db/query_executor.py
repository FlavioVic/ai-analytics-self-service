from typing import Any

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logger import log
from app.domain.exceptions import QueryExecutionError, UnsafeQueryError
from app.domain.ports.query_port import QueryExecutorPort
from app.security.sql_validator import is_sql_query_safe


class SQLAlchemyQueryExecutor(QueryExecutorPort):
    """
    Validates and executes a SELECT query against a PostgreSQL database
    via an active SQLAlchemy session.

    Enforces:
    - SQL safety validation before execution
    - A read-only transaction, so nothing the query does can write
    - A switch to a role that only has SELECT (settings.SQL_READONLY_ROLE)
    - A statement-level timeout (configurable via settings)
    - A hard row-count limit to prevent runaway result sets
    - A rollback at the end, so the session never keeps the query's state
    """

    def __init__(self, db: Session) -> None:
        self._db = db

    def execute(self, sql_query: str) -> list[dict[str, Any]]:
        if not is_sql_query_safe(sql_query):
            log.warning("Query recusada pelo validator: %.200s", sql_query)
            raise UnsafeQueryError("Apenas consultas SELECT são permitidas.")

        try:
            log.info(
                "Executando SQL (limite %s linhas, timeout %ss)",
                settings.MAX_SQL_ROWS,
                settings.SQL_TIMEOUT_SECONDS,
            )
            # Começa do zero para que SET TRANSACTION seja o primeiro comando da transação.
            self._db.rollback()
            self._db.execute(text("SET TRANSACTION READ ONLY"))
            if settings.SQL_READONLY_ROLE:
                self._db.execute(text(f'SET LOCAL ROLE "{settings.SQL_READONLY_ROLE}"'))
            self._db.execute(
                text(f"SET LOCAL statement_timeout = '{int(settings.SQL_TIMEOUT_SECONDS)}s'")
            )
            result = self._db.execute(text(sql_query))
            columns = list(result.keys())
            rows = result.fetchmany(settings.MAX_SQL_ROWS)

            if len(rows) == settings.MAX_SQL_ROWS:
                log.warning("Resultado truncado no limite de %s linhas", settings.MAX_SQL_ROWS)

            return [dict(zip(columns, row, strict=True)) for row in rows]

        except (UnsafeQueryError, QueryExecutionError):
            raise
        except Exception as exc:
            log.error("Erro ao executar SQL: %s", exc)
            raise QueryExecutionError(f"Erro ao executar consulta: {exc}") from exc
        finally:
            # Desfaz a transação só leitura e a troca de papel.
            self._db.rollback()
