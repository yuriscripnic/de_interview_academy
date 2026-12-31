## Key idea

Join (or cross join) the one-row `report_date` table so the cutoff is
deterministic, then compare `hire_date` directly against
`day - INTERVAL '6 months'`.

## Sargability

Wrapping the column in a function such as `DATEDIFF(...)` prevents index use.
Filtering the *column against a computed boundary* (`hire_date >= boundary`)
keeps the predicate sargable and is the senior-level point.

## Dialect notes

- DuckDB/Postgres: `day - INTERVAL '6 months'`.
- SQLite: `date(day, '-6 months')`.
- SQL Server: `DATEADD(MONTH, -6, day)`.
- MySQL: `day - INTERVAL 6 MONTH`.

Clarify boundary inclusivity: this problem counts the exact cutoff date as
included. Calendar-month arithmetic handles month-end lengths (e.g. Aug 31 minus
6 months).
