from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class QueryResult:
    """Represents the full result of a natural language query execution."""

    natural_language_query: str
    sql_query: str
    rows: list[dict[str, Any]]
    interpretation: str
