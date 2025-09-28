import sqlite3
from typing import Optional


def create_connection(db_file: str) -> sqlite3.Connection:
    """Create and return a sqlite3 connection to the specified database file.

    The function will create the file if it does not exist. The returned
    connection uses the default sqlite3.Row behavior unless caller changes it.
    """
    conn = sqlite3.connect(db_file)
    return conn
