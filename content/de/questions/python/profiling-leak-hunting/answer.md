- **`cProfile`** — deterministic function-level time; read cumulative time
  first. `timeit` for micro-benchmarks, `time.perf_counter()` for walls.
- **`tracemalloc`** — allocation tracking with snapshots and diffs: take
  snapshot A, run the suspicious step, diff — the top allocation sites are your
  leak. `gc` counters and `objgraph` for reference-cycle hunts.
- **Classic leaks** — unbounded `lru_cache(maxsize=None)` / module-level dicts
  that grow with data, reference cycles through `__del__` (pre-3.4 semantics
  linger in C extensions), unclosed files/connections, threads/queues that
  never drain, caches keyed by unbounded strings.
- **Performance order:** measure → fix algorithm/data-structure choice →
  vectorize or push down to the engine (NumPy/SQL/Spark) → only then micro-
  optimize. "Profiling first" is the expected opening sentence.
