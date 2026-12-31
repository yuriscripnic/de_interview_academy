import sqlite3
import tempfile
import os
import solution

with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, "test.db")
    with solution.open_db(path) as conn:
        conn.execute("CREATE TABLE t (x INTEGER)")
        conn.execute("INSERT INTO t VALUES (1)")
    # Connection is closed after the with block.
    try:
        conn.execute("SELECT 1")
        raise AssertionError("connection should be closed")
    except sqlite3.ProgrammingError:
        pass
    # Commit persisted the row.
    check = sqlite3.connect(path)
    try:
        assert check.execute("SELECT x FROM t").fetchall() == [(1,)]
    finally:
        check.close()
