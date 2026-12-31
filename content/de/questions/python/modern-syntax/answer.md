- **`match/case`** (3.10) — structural pattern matching: destructures nested
  sequences, mappings, and class patterns with guards; `case _:` is the
  default. Cleaner than `if/elif` chains over JSON shapes.
- **Walrus `:=`** (3.8) — assign inside an expression: `while chunk := f.read(n):`
  — kills the loop-priming idiom.
- **`except*`** (3.11) — handles `ExceptionGroup`s raised by `TaskGroup`/
  `gather`; one `except* ValueError` per type, never mixed with plain `except`.
- **PEP 604/695** — `X | None` unions (3.10); `class Box[T]`, `def f[T](x: T)`
  generic syntax (3.12) replacing `TypeVar` boilerplate.
- **`X | Y` type unions in `isinstance`** (3.10) — `isinstance(x, int | float)`
  works.

Worth one rehearsed sentence each — these read as "writes modern Python."
