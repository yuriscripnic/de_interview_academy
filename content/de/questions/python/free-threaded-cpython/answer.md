Since 3.13 there is an official **free-threaded build** (`python3.13t`) with
the GIL disabled — Python threads finally run bytecode in parallel. Making
refcounting thread-safe is the cost: biased reference counting, per-object
locks / critical sections, mimalloc allocator, immortalized objects. Expect a
few-percent single-thread slowdown; multi-thread speedups only materialize on
parallelizable pure-Python work, and C extensions must be audited
(`import sys._is_gil_enabled()` to check at runtime).

Related, 3.14 adds **`InterpreterPoolExecutor`** — a pool of sub-interpreters,
each with its own GIL, sharing a process: cheaper than multiprocessing, more
isolated than threads. `concurrent.futures` picks it with
`interpreter_pool_executor` (per-thread GIL semantics).

**Interview framing:** the classic answer "threads never parallelize
pure-Python compute" is now build-dependent. Say: default build → unchanged;
free-threaded build → threads scale; and mention that ecosystem wheels are
still the practical constraint. Mentioning this signals current knowledge.
