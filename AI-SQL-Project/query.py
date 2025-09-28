import sqlite3
from typing import List, Optional, Sequence, Any


def dict_factory(cursor: sqlite3.Cursor, row: sqlite3.Row):
    return {col[0]: row[idx] for idx, col in enumerate(cursor.description)}


def select_from_table(
    conn: sqlite3.Connection,
    table: str,
    columns: str = '*',
    where: Optional[str] = None,
    params: Optional[Sequence[Any]] = None,
) -> List[dict]:
    """Simple helper to run a SELECT and return list of row dicts.

    Args:
        conn: sqlite3 connection
        table: table name (not sanitized here; caller is responsible)
        columns: columns to select (string)
        where: optional WHERE clause (without the 'WHERE' keyword)
        params: optional parameters for the query

    Returns:
        List of dictionaries representing rows.

    Note: This is a minimal helper intended for small scripts. For production
    code, ensure proper sanitation and use parameterized queries for identifiers
    or a query builder.
    """
    sql = f"SELECT {columns} FROM {table}"
    if where:
        sql += f" WHERE {where}"

    cur = conn.cursor()
    # Use row factory for dict-like rows temporarily
    old_factory = conn.row_factory
    conn.row_factory = dict_factory
    try:
        cur = conn.execute(sql, params or [])
        rows = cur.fetchall()
        return rows
    finally:
        conn.row_factory = old_factory
