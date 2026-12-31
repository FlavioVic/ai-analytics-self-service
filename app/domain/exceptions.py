class DomainException(Exception):  # noqa: N818 — nome público usado nas rotas
    """Base class for all domain exceptions."""


class UnsafeQueryError(DomainException):
    """Raised when a SQL query fails security validation."""


class AIServiceError(DomainException):
    """Raised when the AI service fails to convert NL to SQL."""


class QueryExecutionError(DomainException):
    """Raised when a validated SQL query fails during execution."""


class SchemaIntrospectionError(DomainException):
    """Raised when database schema introspection fails."""
