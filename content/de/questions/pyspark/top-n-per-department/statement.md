# Top N Per Department

The input DataFrame `employees` has columns `dept STRING, name STRING, salary INT`.
Given an integer `n` (>= 0), return the top `n` highest-paid employees in each
department.

- Rank within each department by `salary` descending.
- Break salary ties deterministically by `name` ascending (`row_number()`).
- Return the columns `dept, name, salary`.
- If `n == 0`, return an empty DataFrame with those columns.
- Row order is not significant.

Implement `top_per_department(spark, employees, n) -> DataFrame`.
