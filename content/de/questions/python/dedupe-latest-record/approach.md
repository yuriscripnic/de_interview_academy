## Key idea

Track `latest[key]` in a dict: overwrite when the incoming record's timestamp
is `>=` the stored one (tie goes to later input). One pass, O(unique keys)
memory, O(n) time plus sorting keys.

## Tie-breaking gotcha

`>` vs `>=` on equal timestamps is the classic bug. Decide explicitly: here the
later record in arrival order replaces the earlier one (`>=`), which matches
"last write wins" CDC collapse.

## At scale

For unordered big data, distributed dedup uses `ROW_NUMBER() OVER (PARTITION BY
key ORDER BY ts DESC)` or a keyed state store; for bounded memory per key, keep
only the latest record, not all history.
