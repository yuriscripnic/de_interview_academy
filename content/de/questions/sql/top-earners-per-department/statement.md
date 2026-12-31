# Top Earners Per Department

The table `employees(id INTEGER, name VARCHAR, department VARCHAR, salary INTEGER)`
lists employees and their salaries.

Return up to the **3 highest-paid employees in each department**.

- Rank employees inside each department by `salary` descending.
- Break salary ties deterministically by `name` ascending (use `ROW_NUMBER()`).
- Return the columns `department, name, salary`.
- Order the result by `department` ascending, then `salary` descending, then
  `name` ascending.
- Departments with fewer than 3 employees return all their employees.
- If the table is empty, return no rows.
