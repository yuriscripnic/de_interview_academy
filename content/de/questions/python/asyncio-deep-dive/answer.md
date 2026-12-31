- **Coroutines vs Tasks vs Futures** — a coroutine is the declared async
  function (does nothing until awaited); `create_task` schedules it
  concurrently and wraps it in a Task (a Future that runs itself);
  a Future is the low-level awaitable result holder.
- **`gather(*aws)`** — runs all, first exception propagates (siblings keep
  running unless you cancel them); `return_exceptions=True` collects errors as
  values. **`TaskGroup`** (3.11+) — structured concurrency: any failure cancels
  all siblings and raises an `ExceptionGroup`; the default for new code.
- **Cancellation** — delivered as `CancelledError` at the next `await`;
  correct code cleans up in `finally`/`except CancelledError` and re-raises.
  Shield a critical section with `asyncio.shield`.
- **`asyncio.Lock` vs `threading.Lock`** — never mix them: the asyncio lock
  yields to the event loop instead of blocking the thread; a `threading.Lock`
  held across an await stalls the whole loop.
- **The trap question:** "does async make blocking code non-blocking?" — No.
  A sync call (`requests`, `time.sleep`, heavy CPU) inside a coroutine blocks
  the entire loop; you need async-native libraries or `loop.run_in_executor`.

**DE relevance:** high-concurrency API ingestion (hundreds of sockets) with
`Semaphore`-bounded fan-out; async generators (`async for`) stream pages.
