## Key idea

Validate per record, never raise: collect `reasons` per row and keep going so
one bad row does not hide the other 999. Return valid rows and indexed errors
together; a batch job/airflow task can report all failures at once.

## Rules that bite

- `bool` is a subclass of `int` in Python — check booleans before ints, and
  reject bools for int/float.
- Validate fields in a pinned schema order so error lists are deterministic.
- On a type error, skip value constraints for that field (they could raise).
- Extra fields are allowed; missing optional fields pass.

## Why not fail fast?

Fail-fast stops at the first bad row and forces repeated reruns to discover the
rest. Data pipelines prefer a full error report (or dead-letter queue) per run.
