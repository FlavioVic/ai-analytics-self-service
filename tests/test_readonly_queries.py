"""
Garante que o SQL gerado pela IA não consegue escrever nem sair do banco,
mesmo quando passa pelo validador de texto.

As consultas vão direto ao executor, contra o Postgres de verdade.
"""
import pytest
from sqlalchemy import text

from app.core.database import SessionLocal
from app.domain.exceptions import QueryExecutionError, UnsafeQueryError
from app.infrastructure.db.query_executor import SQLAlchemyQueryExecutor
from app.security.sql_validator import is_sql_query_safe


@pytest.fixture()
def executor():
    db = SessionLocal()
    try:
        yield SQLAlchemyQueryExecutor(db)
    finally:
        db.close()


class TestValidatorNewRules:
    def test_allows_cte(self):
        assert is_sql_query_safe("WITH t AS (SELECT 1 AS x) SELECT x FROM t") is True

    def test_blocks_select_into(self):
        assert is_sql_query_safe("SELECT * INTO copia FROM customers") is False

    def test_blocks_row_lock(self):
        assert is_sql_query_safe("SELECT * FROM customers FOR UPDATE") is False

    @pytest.mark.parametrize(
        "sql",
        [
            "SELECT pg_read_file('/etc/passwd')",
            "SELECT pg_sleep(30)",
            "SELECT set_config('statement_timeout', '0', false)",
            "SELECT dblink_connect('host=evil')",
            "SELECT pg_terminate_backend(1)",
        ],
    )
    def test_blocks_dangerous_functions(self, sql):
        assert is_sql_query_safe(sql) is False


class TestReadOnlyExecution:
    def test_runs_as_readonly_role(self, executor):
        rows = executor.execute("SELECT current_user AS quem")
        assert rows == [{"quem": "gamestore_readonly"}]

    def test_transaction_is_read_only(self, executor):
        rows = executor.execute("SELECT current_setting('transaction_read_only') AS ro")
        assert rows == [{"ro": "on"}]

    def test_side_effect_function_is_refused(self, executor):
        # nextval escreve na sequência e passa pelo validador de texto:
        # quem barra é a transação só leitura.
        seq = "readonly_test_seq"
        with executor._db.bind.begin() as conn:
            conn.execute(text(f"CREATE SEQUENCE IF NOT EXISTS {seq}"))
        with pytest.raises(QueryExecutionError):
            executor.execute(f"SELECT nextval('{seq}')")

    def test_superuser_function_is_refused_even_past_validator(self, executor):
        # pg_ls_waldir lista arquivos do servidor e não está na lista do
        # validador; o papel sem privilégios é que impede.
        assert is_sql_query_safe("SELECT * FROM pg_ls_waldir()") is True
        with pytest.raises(QueryExecutionError):
            executor.execute("SELECT * FROM pg_ls_waldir()")

    def test_validator_still_runs_first(self, executor):
        with pytest.raises(UnsafeQueryError):
            executor.execute("DROP TABLE customers")

    def test_session_is_clean_after_query(self, executor):
        executor.execute("SELECT 1 AS x")
        role = executor._db.execute(text("SELECT current_user")).scalar()
        assert role != "gamestore_readonly"
