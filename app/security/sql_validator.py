import re

# Statements that must never appear in a user-supplied query.
# Uses word-boundary anchors so e.g. "SELECT" inside a string literal
# containing "INSELECTME" does not trigger a false positive.
_FORBIDDEN_PATTERN = re.compile(
    r"\b("
    r"DROP|DELETE|UPDATE|INSERT|TRUNCATE|ALTER|CREATE|"
    r"GRANT|REVOKE|COMMIT|ROLLBACK|SAVEPOINT|"
    r"EXECUTE|EXEC|CALL|COPY|VACUUM|ANALYZE|"
    r"LOAD|IMPORT|EXPORT|MERGE|REPLACE|"
    r"SET\s+ROLE|SET\s+SESSION\s+AUTHORIZATION"
    r")\b",
    re.IGNORECASE | re.DOTALL,
)


def _strip_sql_comments(sql: str) -> str:
    """Remove single-line (--) and multi-line (/* */) SQL comments."""
    sql = re.sub(r"--[^\n]*", "", sql)
    sql = re.sub(r"/\*.*?\*/", "", sql, flags=re.DOTALL)
    return sql


def is_sql_query_safe(sql: str) -> bool:
    """
    Returns True only if the query is a safe, single SELECT statement.

    Checks performed (in order):
    1. Strip SQL comments so they cannot be used to hide forbidden keywords.
    2. Must start with SELECT after stripping whitespace.
    3. Must be a single statement (no additional ; after the main query).
    4. Must not contain any mutation or DDL keywords.
    """
    clean = _strip_sql_comments(sql).strip()

    if not clean.upper().startswith("SELECT"):
        return False

    # Block multiple statements — split on ';', ignore the trailing empty token
    statements = [s for s in clean.split(";") if s.strip()]
    if len(statements) > 1:
        return False

    if _FORBIDDEN_PATTERN.search(clean):
        return False

    return True
