# Producer-Consumer Queue Pipeline

Implement `process_records(records, worker, *, worker_count=2, max_queue_size=4)`
using a bounded `queue.Queue(maxsize=max_queue_size)` and worker threads.

- A producer pushes each record from `records` into the queue.
- `worker_count` consumer threads pull records and apply `worker(record)`,
  collecting each result.
- Use a sentinel value per consumer to shut them down cleanly; join all threads
  before returning. Ensure every record is processed exactly once.
- Return the list of results (order is not guaranteed).
- An empty `records` returns `[]`.
- Validate `worker_count >= 1` and `max_queue_size >= 1` with `ValueError`.
