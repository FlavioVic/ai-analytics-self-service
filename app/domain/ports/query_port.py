from abc import ABC, abstractmethod
from typing import Any


class QueryExecutorPort(ABC):
    """Contract for any service that executes a SQL query and returns rows."""

    @abstractmethod
    def execute(self, sql_query: str) -> list[dict[str, Any]]:
        """
        Validates and executes a SQL query.

        Returns:
            A list of row dicts (column name → value).

        Raises:
            UnsafeQueryError: if the query fails security validation.
            QueryExecutionError: if the query fails during execution.
        """
