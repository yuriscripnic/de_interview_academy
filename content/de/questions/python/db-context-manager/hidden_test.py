import sqlite3
import tempfile
import os
import solution

with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, "test.db")
    with solution.open_db(path) as conn:
        conn.execute("CREATE TABLE t (x INTEGER)")
        conn.execute("INSERT INTO t VALUES (1)")

    # Rollback on exception, connection still closed.
    try:
        with solution.open_db(path) as conn2:
            conn2.execute("INSERT INTO t VALUES (2)")
            raise RuntimeError("boom")
    except RuntimeError:
        pass
    else:
        raise AssertionError("exception should propagate")
    try:
        conn2.execute("SELECT 1")
        raise AssertionError("connection should be closed after exception")
    except sqlite3.ProgrammingError:
        pass
    check = sqlite3.connect(path)
    try:
        rows = check.execute("SELECT x FROM t ORDER BY x").fetchall()
    finally:
        check.close()
    assert rows == [(1,)], rows

    # Early return still commits and closes.
    def early(path):
        with solution.open_db(path) as c:
            c.execute("INSERT INTO t VALUES (3)")
            return c

    returned = early(path)
    try:
        returned.execute("SELECT 1")
        raise AssertionError("connection should be closed after return")
    except sqlite3.ProgrammingError:
        pass
    check = sqlite3.connect(path)
    try:
        rows = check.execute("SELECT x FROM t ORDER BY x").fetchall()
    finally:
        check.close()
    assert rows == [(1,), (3,)], rows
