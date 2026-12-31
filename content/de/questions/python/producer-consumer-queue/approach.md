## Key idea

`queue.Queue(maxsize=N)` provides thread safety and backpressure: `put()`
blocks when the queue is full and `get()` blocks when empty. Unbounded queues
hide overload until memory runs out.

## Shutdown pattern

Push real records first, then one sentinel per consumer. Each consumer exits
when it sees a sentinel. Call `task_done()` for every item (including
sentinels) so `queue.join()` correctly waits for all work, then join threads.

## Pitfalls

- Putting sentinels before records can let consumers exit early.
- Forgetting `task_done()` makes `join()` hang.
- Appending to a shared list needs a lock (or use a thread-safe collector) to
  avoid lost results.
