CPython frees an object the moment its refcount hits zero; a separate
generational cycle detector (`gc` module) collects reference cycles that
refcounting can never reach. `weakref` lets caches and observers point
at objects without keeping them alive. Small ints and short strings are
interned — the source of most `is`-identity surprises.
