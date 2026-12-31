# Recent Hires

The table `employees(id INTEGER, name VARCHAR, hire_date DATE)` holds employee
hire dates. A one-row table `report_date(day DATE)` provides the reference date
"today".

Return employees hired in the past 6 calendar months: rows whose `hire_date` is
**on or after** `report_date.day` minus 6 calendar months. The cutoff is
inclusive (`>=`), and "6 months" means calendar months, not 180 days.

- Return the columns `id, name, hire_date`.
- Order the result by `hire_date` descending, then `id` ascending.
- Keep the predicate sargable: compare the `hire_date` column directly to the
  computed boundary instead of wrapping the column in a date-difference function.
- If no employee qualifies, return no rows.

Write DuckDB SQL. Do not rely on `CURRENT_DATE`; use `report_date.day` so tests
are deterministic.
