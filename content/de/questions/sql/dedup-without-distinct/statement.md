# Deduplicate Without DISTINCT

The table `employees(id INTEGER, email VARCHAR, updated_at DATE)` contains rows
that may share an email address.

Deduplicate the table so there is **one row per email**:

- Keep the row with the greatest `updated_at` for each email.
- If an email has multiple rows with the same greatest `updated_at`, keep the
  row with the greatest `id`.
- Do **not** use the `DISTINCT` keyword.
- Return the columns `id, email, updated_at`, ordered by `id` ascending.
- If the table is empty, return no rows.
