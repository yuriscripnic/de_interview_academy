SELECT e.id, e.name, e.hire_date
FROM employees e
CROSS JOIN report_date r
WHERE e.hire_date >= r.day - INTERVAL '6 months'
ORDER BY e.hire_date DESC, e.id ASC
