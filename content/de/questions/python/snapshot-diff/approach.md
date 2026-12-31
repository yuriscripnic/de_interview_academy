## Key idea

Index each snapshot by primary key into dicts, then set algebra on key sets:
`inserted = new_keys - old_keys`, `deleted = old_keys - new_keys`; for
`old_keys & new_keys`, compare full records to classify updated vs unchanged.
O(n) hashing plus sorting by key.

## DE connection

This is CDC/reconciliation in miniature: snapshot-to-snapshot diff, merge/upsert
generation, and detecting late-arriving changes. Name that connection in an
interview.

## Details

Records can have identical keys with changed fields (update) or reordered but
equal values (unchanged). Return original record dicts unchanged.
