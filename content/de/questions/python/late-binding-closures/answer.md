A closure captures the **variable**, not its value at capture time. All
lambdas created in one loop share the same loop variable, and by the time
any of them is called, the loop has finished and the variable holds its
final value:

```python
cols = ["a", "b", "c"]
transforms = [lambda df: df[col] for col in cols]
[t(df) for t in transforms]          # every one selects column "c"

transforms = [lambda df, col=col: df[col] for col in cols]
[t(df) for t in transforms]          # fix: bind via default arg → a, b, c
```

**Other fixes:** `functools.partial(fn, col)`, or a factory function that
creates the closure inside a fresh scope per iteration.

**DE relevance:** building per-column / per-table callbacks and task
factories in loops — Airflow task generation, per-partition writers,
dynamic validators. The bug is invisible until the generated callables
run *after* the loop, which is the normal case.
