# Snapshot Diff of Record Sets

Given two snapshots `old` and `new` (lists of record dicts with unique values
of field `key`), compute the changes required to turn `old` into `new`.

Return a dict:

- `"inserted"`: records present only in `new`, **sorted by key ascending**.
- `"deleted"`: records present only in `old`, **sorted by key ascending**.
- `"updated"`: for keys present in both snapshots where the full old record
  differs from the full new record, dicts
  `{"key": key_value, "old": old_record, "new": new_record}` sorted by key
  ascending.
- Records whose key exists in both and whose old/new dicts are equal are
  unchanged and omitted.
- Empty snapshots produce empty lists for all three categories.
