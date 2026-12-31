# Null Profile

Before cleaning missing values, profile them. The input DataFrame `people` can
have **any schema**.

Return a DataFrame with one row per input column, in the same column order as
the input, containing:

- `column_name STRING` — the input column name.
- `null_count BIGINT` — the number of rows where that column is NULL.

A column with no nulls reports `0`. An empty DataFrame reports `0` for every
column. Row order must match the input column order.

Implement `null_profile(spark, people) -> DataFrame`.
