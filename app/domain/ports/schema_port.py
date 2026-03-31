from abc import ABC, abstractmethod


class SchemaInspectorPort(ABC):
    """Contract for any service that provides the database schema as DDL text."""

    @abstractmethod
    def get_schema_ddl(self) -> str:
        """
        Returns a DDL-style text representation of the database schema,
        suitable for use as context in an LLM prompt.
        """
