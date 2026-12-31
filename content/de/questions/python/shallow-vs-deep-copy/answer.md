Three levels of "copy":

- `b = a` — copies nothing; `b` is another name for the same object.
- **Shallow** (`a.copy()`, `list(a)`, `a[:]`, `dict(a)`, `copy.copy(a)`) —
  new outer container, but nested objects stay shared references.
- **Deep** (`copy.deepcopy(a)`) — recursively copies everything, using a
  memo table so cyclic structures don't loop forever.

```python
import copy

rows = [{"id": 1}, {"id": 2}]
shallow = rows.copy()
shallow[0]["id"] = 99       # rows[0]["id"] is now 99 too!
deep = copy.deepcopy(rows)  # fully independent
```

**When it bites:** shallow-copying a list of dicts (rows), then mutating a
"copied" record in place — e.g. normalizing rows before load while expecting
the raw list to stay pristine. Immutable leaves (ints, strings, tuples of
immutables) make shallow and deep effectively identical; nested containers
are where the difference shows.
