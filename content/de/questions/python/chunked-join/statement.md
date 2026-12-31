# Join Two Large Datasets in Chunks

Implement `join_datasets(left_path, right_path, key, chunk_size)` that performs
an inner join of two CSV files without loading either file fully into memory.

- Both files have a header row (use `csv.DictReader`) and string values.
- Read each file in chunks of at most `chunk_size` data rows.
- Match rows where `left[key] == right[key]`.
- Each output row is a dict combining the matched left and right rows: all
  columns from both rows, with `key` present; if a non-key column name exists in
  both files, the right row's value wins.
- Return a list of joined row dicts sorted by `(row[key], json.dumps(row, sort_keys=True))`.
- Raise `ValueError` if `chunk_size < 1`.
- Empty files (header only) or unmatched keys yield `[]`.
