# Deduplicate Keeping the Latest Record

Given a list of record dicts, keep one record per value of `key`:

- Keep the record with the greatest value of field `ts_field` (timestamps are
  comparable values — ISO strings in the tests; comparison uses Python `>=`).
- If two records for the same key have equal timestamps, the record appearing
  **later** in the input wins (`>=`).
- Return the kept record dicts unchanged, sorted by key value ascending.
- Empty input returns `[]`.
