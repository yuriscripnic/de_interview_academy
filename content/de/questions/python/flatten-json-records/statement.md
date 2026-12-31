# Flatten Nested JSON Records

Implement `flatten_records(records: list[dict]) -> list[dict]` returning one
flattened dict per input record using dotted paths (for example
`{"a": {"b": 1}}` becomes `{"a.b": 1}`).

Pinned rules:

- A non-empty nested `dict` is flattened recursively with `"."` separators.
- A `list` whose elements are all scalars (no `dict` or `list` elements),
  including an empty list, is kept as a leaf value under its key.
- A non-empty `list` containing any `dict` or `list` is flattened by numeric
  index (`{"items": [{"id": 1}]}` becomes `{"items.0.id": 1}`); scalars inside
  such a list appear at their index (e.g. `"0"`, `"1"`).
- An empty `dict` is kept as a leaf value `{}` under its key.
- Strings, numbers, booleans, and `None` are leaves.
- A top-level empty record `{}` produces `{}`.
- Return records in input order; do not mutate the input records.
