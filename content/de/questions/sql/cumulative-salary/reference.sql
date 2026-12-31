SELECT
    employee_id,
    name,
    pay_date,
    monthly_salary,
    SUM(monthly_salary) OVER (
        PARTITION BY employee_id
        ORDER BY pay_date ASC, monthly_salary ASC
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS running_total
FROM payments
ORDER BY employee_id ASC, pay_date ASC, monthly_salary ASC
