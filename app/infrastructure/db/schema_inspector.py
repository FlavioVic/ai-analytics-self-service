from sqlalchemy import inspect as sa_inspect
from sqlalchemy.engine import Engine

from app.domain.exceptions import SchemaIntrospectionError
from app.domain.ports.schema_port import SchemaInspectorPort


class SQLAlchemySchemaInspector(SchemaInspectorPort):
    """
    Introspects the live database schema via SQLAlchemy and renders it as
    DDL-style text for use as context in an LLM prompt.

    The result is cached after the first call since the schema is stable
    for the lifetime of the application.
    """

    def __init__(self, engine: Engine) -> None:
        self._engine = engine
        self._cached_ddl: str | None = None

    def get_schema_ddl(self) -> str:
        if self._cached_ddl is None:
            self._cached_ddl = self._introspect()
        return self._cached_ddl

    def _introspect(self) -> str:
        try:
            inspector = sa_inspect(self._engine)
            return self._render_ddl(inspector)
        except Exception as exc:
            raise SchemaIntrospectionError(
                f"Falha ao introspectar o schema do banco: {exc}"
            ) from exc

    def _render_ddl(self, inspector) -> str:
        tables = sorted(inspector.get_table_names())
        parts: list[str] = []

        for table in tables:
            columns = inspector.get_columns(table)
            foreign_keys = inspector.get_foreign_keys(table)
            pk_constraint = inspector.get_pk_constraint(table)
            pk_cols = set(pk_constraint.get("constrained_columns", []))

            col_lines: list[str] = []
            for col in columns:
                col_type = str(col["type"])
                flags: list[str] = []
                if col["name"] in pk_cols:
                    flags.append("PRIMARY KEY")
                if not col.get("nullable", True) and col["name"] not in pk_cols:
                    flags.append("NOT NULL")
                suffix = f"  -- {' '.join(flags)}" if flags else ""
                col_lines.append(f"    {col['name']} {col_type}{suffix}")

            for fk in foreign_keys:
                local = ", ".join(fk["constrained_columns"])
                ref_table = fk["referred_table"]
                ref_cols = ", ".join(fk["referred_columns"])
                col_lines.append(
                    f"    -- FK: {local} → {ref_table}({ref_cols})"
                )

            body = ",\n".join(col_lines)
            parts.append(f"TABLE {table} (\n{body}\n);")

        return "\n\n".join(parts)
