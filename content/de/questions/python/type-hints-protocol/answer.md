Hints are not enforced at runtime — they serve readers, IDEs, and static
checkers (mypy/pyright). Modern syntax: `list[dict]`, `X | None`,
generics. `typing.Protocol` is structural typing ("duck typing, but
checked"): any object with the right methods satisfies it, no
inheritance required — ideal for "accept anything that can `fetch()`".

**Senior angle:** hints are how you document data contracts between
pipeline stages — the schema of a record travels with the code.
