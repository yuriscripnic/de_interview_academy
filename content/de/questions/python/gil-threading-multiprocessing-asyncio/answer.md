The **GIL** is a CPython mutex that lets only one thread execute Python
bytecode at a time. It is released during blocking I/O and by most C
extensions (NumPy, zlib, DB drivers) — so threads parallelize *waiting*,
never pure-Python *compute*.

- **Threading** — I/O-bound work (HTTP calls, DB queries, file/network
  I/O). Shared memory, cheap to start; GIL is released while waiting.
- **Multiprocessing** — CPU-bound pure Python (parsing, transforms).
  Separate interpreters, true use of all cores; cost is pickling data
  between processes, higher memory, no shared state.
- **asyncio** — I/O-bound at high concurrency (thousands of sockets).
  Single-threaded cooperative multitasking; needs async-native libraries
  (aiohttp, asyncpg). One blocking call stalls the entire event loop.

**Rule of thumb:** CPU-bound → processes (or push the work into
NumPy/Spark, which release or sidestep the GIL); a handful of I/O tasks →
threads; massive I/O concurrency → asyncio. At DE scale the usual answer
is "don't fight the GIL in one process — distribute with Spark/Ray."
