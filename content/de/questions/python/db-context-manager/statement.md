# Database Connection Context Manager

Implement a context manager `open_db(path)` that opens a SQLite connection with
`sqlite3.connect(path)` and safely manages its transaction and lifetime.

- On normal exit from the `with` block, commit the transaction.
- If an exception occurs inside the block, roll back and re-raise the exception.
- Always close the connection, whether the block succeeds, raises, or returns
  early.
- Yield the connection object from the context manager.
- `open_db(path)` should work as a generator-based context manager
  (`contextlib.contextmanager`).
