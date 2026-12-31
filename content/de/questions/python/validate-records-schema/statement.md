# Validate Records Against a Schema

Implement `validate_records(records: list[dict], schema: dict) -> dict`.
Validation must collect **every** bad record and reason instead of raising on
the first error.

Schema format: `schema` maps field name to a spec dict with:

- `type`: one of `"int"`, `"float"`, `"str"`, `"bool"`.
  `bool` accepts only booleans; `int` rejects booleans; `float` accepts `int`
  or `float` but not booleans; `str` accepts strings.
- optional `required` (default `False`): when true, a missing field is an error.
- optional `min` / `max` (numbers) for `int`/`float` fields; inclusive bounds.
- optional `min_length` (int) for `str` fields; length must be `>= min_length`.

Reasons are pinned strings, checked in schema field insertion order, and all
applicable reasons for a record are included:

- missing required field: `"missing:<field>"`
- wrong type: `"type:<field>:<expected_type>"`
- `min`/`max` violation: `"range:<field>"`
- `min_length` violation: `"min_length:<field>"`

A field with a wrong type gets no range/length reason for that field. Extra
fields not in the schema are allowed and preserved. Missing optional fields are
not errors. Return:

```
{"valid": [record, ...], "errors": [{"index": int, "reasons": [str, ...]}, ...]}
```

`valid` contains the original record dicts (in input order) that had no
reasons; `errors` contains one entry per failing record with its original index.
