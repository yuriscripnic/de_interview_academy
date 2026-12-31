At-least-once: retries may duplicate; exactly-once: duplicates are impossible
(requires transactional/atomic commit or dedup downstream). Make writes
idempotent with a deterministic idempotency key (event id / business key +
window) and `INSERT ... ON CONFLICT DO NOTHING` or an idempotency table checked
in the same transaction. This is why sinks dedup by key instead of trusting
upstream.
Code: pending
