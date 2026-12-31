Pythonic style is **EAFP** ("easier to ask forgiveness than permission"):
try the operation, catch the failure — one step, atomic, race-free.
**LBYL** ("look before you leap") checks first (`if key in d:`) — two
steps, can race with other writers.

```python
try:
    parse(row)
except (KeyError, ValueError) as e:
    raise BadRow(f"row {i}") from e    # keeps the root cause in the traceback
```

Catch narrow exceptions — never a bare `except:` — and use
`raise ... from e` when translating, so the original cause survives.
Matters when a batch job must surface exactly which record failed.
