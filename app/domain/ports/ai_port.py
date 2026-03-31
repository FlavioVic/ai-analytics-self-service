from abc import ABC, abstractmethod


class NLToSQLPort(ABC):
    """Contract for any service that converts natural language to SQL."""

    @abstractmethod
    def convert(self, natural_language_query: str) -> tuple[str, str]:
        """
        Converts a natural language query to SQL.

        Returns:
            (interpretation, sql_query) — a human-readable explanation
            of what was understood, and the generated SQL string.
        """
