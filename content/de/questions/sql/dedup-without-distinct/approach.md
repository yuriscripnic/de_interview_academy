## Key idea

Deduplication in pipelines is usually "pick one row per key". Use
`ROW_NUMBER() OVER (PARTITION BY email ORDER BY updated_at DESC, id DESC)` and
keep `rn = 1`.

## Why not GROUP BY the whole row?

`GROUP BY` on every column only collapses fully identical rows; here rows for
the same email have different ids and dates, so it keeps all of them. It also
does not let you choose the latest row.

## Other approaches to mention

- `GROUP BY email` plus `MAX(updated_at)` requires another join to fetch the
  surviving row's id, and still needs a tie-break.
- Deduplicate at ingest time with a staging table and an anti-join/merge, or
  enforce a UNIQUE constraint so duplicates never land in the first place.
- `UNION` (without ALL) deduplicates across sources, not within a group.
