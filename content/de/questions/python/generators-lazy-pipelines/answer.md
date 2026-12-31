Calling a generator function runs **no code** — it returns a generator.
Execution starts at the first `next()`, pauses at each `yield`, and
resumes with all local state intact. Memory is O(1) regardless of stream
length.

```python
def read_rows(path):
    with open(path) as f:
        for line in f:
            yield json.loads(line)

ok = (r for r in read_rows("x.jsonl") if r["ok"])   # nothing ran yet
```

Generator expressions use `()` — lazy — vs a list comprehension's eager
`[]`. Chain generators into parse → filter → transform pipelines so data
flows one record at a time; `yield from` delegates to a sub-generator.
