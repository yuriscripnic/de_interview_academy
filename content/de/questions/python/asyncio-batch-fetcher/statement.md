# Concurrent Batch Fetcher with asyncio

Implement an async function
`fetch_all(items, fetcher, *, concurrency=3, max_retries=2, base_delay=0.01, sleep=None)`
that fetches results for every item concurrently.

- `fetcher(item)` is an async callable returning a result or raising an
  exception.
- Run at most `concurrency` item fetches at once (bounded by an
  `asyncio.Semaphore`). The semaphore may span an item's retries.
- Retry failed items up to `max_retries` times (total attempts =
  `max_retries + 1`). Before retrying after failure number `attempt`
  (0-based: first failure is 0), wait `base_delay * 2 ** attempt` using the
  `sleep` callable if given (await `sleep(delay)`), otherwise `asyncio.sleep`.
- Preserve input order in the returned list of results.
- Use `asyncio.TaskGroup` to run the item tasks; if any item exhausts retries,
  let the `ExceptionGroup` propagate.
- Validate `concurrency >= 1`, `max_retries >= 0`, `base_delay >= 0` with
  `ValueError`.
- Empty `items` returns `[]`.
