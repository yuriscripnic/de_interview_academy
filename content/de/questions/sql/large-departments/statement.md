# Large Departments

The table `employees(id INTEGER, name VARCHAR, department VARCHAR)` lists
employees and their departments.

Return departments with **strictly more than 5 employees**.

- Return the columns `department, headcount` where `headcount` is the number of
  employee rows in that department.
- A department with exactly 5 employees does **not** qualify.
- Row order is not significant.
- If no department qualifies, return no rows.
