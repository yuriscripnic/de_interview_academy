# Dict-as-GROUP-BY Multi-Key Aggregation

Implement `group_aggregate(rows: list[dict], keys: list[str]) -> list[dict]`:
a hand-written SQL `GROUP BY` with a reshape.

- Group rows by the tuple of values at `keys` (in the order given in `keys`).
- For each group emit `{"key": {k: value, ...}, "count": int, "total": float}`
  where:
  - `"key"` maps each field name in `keys` to its group value (in `keys` order).
  - `"count"` is the number of rows in the group (int).
  - `"total"` is the sum of the row's `"amount"` field.
- Coercion rules for `"amount"`: missing or `None` counts as `0.0`; ints and
  floats are converted to float; numeric strings are parsed with `float()`.
  Booleans are rejected with `ValueError`.
- Round `"total"` to 6 decimal places.
- Return groups sorted by the key tuple ascending (natural Python ordering;
  key values are comparable strings/numbers).
- Empty `rows` returns `[]`.
