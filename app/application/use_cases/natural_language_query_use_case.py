from app.domain.entities.query_result import QueryResult
from app.domain.ports.ai_port import NLToSQLPort
from app.domain.ports.query_port import QueryExecutorPort


class NaturalLanguageQueryUseCase:
    """
    Orchestrates a single natural-language analytics query:
      1. Converts the question to SQL via the AI port.
      2. Executes the SQL via the query executor port.
      3. Returns a QueryResult domain entity.

    Depends only on abstractions (ports), never on concrete infrastructure.
    """

    def __init__(self, ai_service: NLToSQLPort, executor: QueryExecutorPort) -> None:
        self._ai = ai_service
        self._executor = executor

    def execute(self, natural_language_query: str) -> QueryResult:
        interpretation, sql_query = self._ai.convert(natural_language_query)
        rows = self._executor.execute(sql_query)
        return QueryResult(
            natural_language_query=natural_language_query,
            sql_query=sql_query,
            rows=rows,
            interpretation=interpretation,
        )
