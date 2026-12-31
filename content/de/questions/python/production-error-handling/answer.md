A failing pipeline needs a policy, not a bare `except:`:

- **Retry** transient errors with backoff + jitter (Q7); **trip a circuit
  breaker** on systemic failure so you fail fast instead of hammering a dead
  dependency (open → cooldown → half-open probe).
- **Dead-letter queue** — records that permanently fail validation go to a
  quarantine store with the error, so the batch completes and bad data is
  inspectable instead of lost or silently dropped.
- **Structured logging** — JSON lines with event, run_id, record key, and
  error class; grep-able and alertable. Log *counts and samples* of bad rows,
  never row payloads (PII).
- **Alert on symptoms** (freshness, row-count deltas, failure rate), not on
  any single exception. Pair with idempotency (Q25 in `python-questions.md`)
  so a rerun after a partial failure is safe.
