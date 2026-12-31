from contextlib import contextmanager
import sqlite3


@contextmanager
def open_db(path):
    conn = sqlite3.connect(path)
    try:
        yield conn
    except Exception:
        conn.rollback()
        raise
    else:
        conn.commit()
    finally:
        conn.close()
