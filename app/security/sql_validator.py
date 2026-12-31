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

# Server functions that read files, talk to other servers, change settings or
# touch other sessions. The read-only role already denies most of them; this is
# a second line that also gives a clear error message.
_FORBIDDEN_FUNCTIONS = re.compile(
    r"\b("
    r"pg_read_file|pg_read_binary_file|pg_ls_dir|pg_stat_file|"
    r"lo_import|lo_export|lo_get|lo_put|"
    r"dblink\w*|"
    r"set_config|pg_sleep\w*|"
    r"pg_terminate_backend|pg_cancel_backend|pg_reload_conf|"
    r"pg_advisory\w*|pg_try_advisory\w*"
    r")\s*\(",
    re.IGNORECASE,
)

# SELECT ... INTO new_table creates a table even though it starts with SELECT.
_SELECT_INTO = re.compile(r"\bINTO\b", re.IGNORECASE)

# Row locks are writes for our purposes.
_LOCKING_CLAUSE = re.compile(r"\bFOR\s+(NO\s+KEY\s+)?(UPDATE|SHARE|KEY\s+SHARE)\b", re.IGNORECASE)


def _strip_sql_comments(sql: str) -> str:
    """Remove single-line (--) and multi-line (/* */) SQL comments."""
    sql = re.sub(r"--[^\n]*", "", sql)
    sql = re.sub(r"/\*.*?\*/", "", sql, flags=re.DOTALL)
    return sql


def is_sql_query_safe(sql: str) -> bool:
    """
    Returns True only if the query is a safe, single read-only statement
    (SELECT, or WITH ... SELECT).

    This is the first line of defence. The executor also runs the query in a
    read-only transaction under a role that only has SELECT, so a query that
    slips past these patterns still cannot write.

    Checks performed (in order):
    1. Strip SQL comments so they cannot be used to hide forbidden keywords.
    2. Must start with SELECT or WITH after stripping whitespace.
    3. Must be a single statement (no additional ; after the main query).
    4. Must not contain any mutation or DDL keywords.
    5. Must not call dangerous server functions, use SELECT ... INTO or lock rows.
    """
    clean = _strip_sql_comments(sql).strip()

    upper = clean.upper()
    if not (upper.startswith("SELECT") or upper.startswith("WITH")):
        return False

    # Block multiple statements — split on ';', ignore the trailing empty token
    statements = [s for s in clean.split(";") if s.strip()]
    if len(statements) > 1:
        return False

    if _FORBIDDEN_PATTERN.search(clean):
        return False

    if _FORBIDDEN_FUNCTIONS.search(clean):
        return False

    return not (_SELECT_INTO.search(clean) or _LOCKING_CLAUSE.search(clean))
