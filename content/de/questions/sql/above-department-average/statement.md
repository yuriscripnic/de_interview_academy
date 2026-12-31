# Above Department Average

The table `employees(id INTEGER, name VARCHAR, department VARCHAR, salary INTEGER)`
lists employees and salaries.

Return employees whose `salary` is **strictly greater than** the average salary
of their own department.

- Return the columns `name, department, salary`.
- A salary exactly equal to the department average does **not** qualify.
- Order the result by `department` ascending, then `salary` descending, then
  `name` ascending.
- If no employee qualifies (including an empty table), return no rows.

Any correct approach is accepted: a correlated subquery, a join against a
per-department aggregate subquery, or a window function (`AVG() OVER (PARTITION
BY department)`) filtered in an outer query.
