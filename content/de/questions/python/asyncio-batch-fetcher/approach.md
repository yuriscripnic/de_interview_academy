## Key idea

Create an `asyncio.Semaphore(concurrency)` and an async task per item that
acquires the semaphore, invokes `fetcher`, and retries on failures with
exponential backoff. Run tasks inside `asyncio.TaskGroup` and store results by
input index so the output order is deterministic.

## Why TaskGroup

`asyncio.TaskGroup` (3.11+) cancels sibling tasks if one fails unexpectedly and
raises an `ExceptionGroup`, unlike naive `gather()` where siblings may keep
running. Injecting `sleep`/backoff makes retry timing testable and keeps tests
fast.

## Trap

`async` does not make blocking calls non-blocking: a synchronous `requests`
call inside a coroutine blocks the entire event loop. Mention `asyncio.to_thread`
or `httpx.AsyncClient` for real work.
