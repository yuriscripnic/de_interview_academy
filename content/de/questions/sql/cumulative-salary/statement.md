# Cumulative Salary

The table `payments(employee_id INTEGER, name VARCHAR, pay_date DATE, monthly_salary INTEGER)`
contains periodic salary payments.

For every payment row, compute that employee's **running total** of
`monthly_salary`: the sum of that employee's payments from the earliest date up
to and including the current row. Use an explicit `ROWS BETWEEN UNBOUNDED
PRECEDING AND CURRENT ROW` frame.

- Order the rows inside each employee by `pay_date` ascending, then
  `monthly_salary` ascending so same-date payments have deterministic order.
- Return the columns `employee_id, name, pay_date, monthly_salary, running_total`.
- Order the output by `employee_id` ascending, `pay_date` ascending,
  `monthly_salary` ascending.
- If the table is empty, return no rows.

Note the difference from the default `RANGE` frame: when two rows share a
`pay_date`, the default frame batches both peers into each other's running
total, while `ROWS` adds them one at a time.
