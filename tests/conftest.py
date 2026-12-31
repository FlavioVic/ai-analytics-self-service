import pytest

from app.core.database import create_tables, engine
from app.core.readonly_role import ensure_readonly_role


@pytest.fixture(scope="session", autouse=True)
def _database_ready():
    """O TestClient não dispara o startup do app, então as tabelas e o papel
    somente leitura são preparados aqui, uma vez por sessão de testes."""
    create_tables()
    ensure_readonly_role(engine)
