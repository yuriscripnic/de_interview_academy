## Key idea

Compute the average salary per department once, then compare each employee's
salary against their department's average.

Three equivalent forms:

1. Correlated subquery: `salary > (SELECT AVG(salary) FROM employees e2 WHERE
   e2.department = e.department)`.
2. Derived-table join: group by department to compute `AVG(salary)`, join back
   to employees, and filter `salary > avg_salary`.
3. Window function: `AVG(salary) OVER (PARTITION BY department)` in a CTE,
   then filter `salary > dept_avg` outside because windows compute after WHERE.

## Common trap

`HAVING salary > AVG(salary)` is wrong: `HAVING` compares aggregates of the
group and has no per-row salary context.
