SELECT id, email, updated_at
FROM (
    SELECT
        id, email, updated_at,
        ROW_NUMBER() OVER (
            PARTITION BY email
            ORDER BY updated_at DESC, id DESC
        ) AS rn
    FROM employees
) ranked
WHERE rn = 1
ORDER BY id ASC
