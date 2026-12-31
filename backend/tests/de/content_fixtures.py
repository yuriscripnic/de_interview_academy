from pathlib import Path

import yaml

HINTS_YAML = "hints:\n" + "".join(
    f"- level: {level}\n  text: hint {level}\n" for level in range(1, 5)
)


def _dump(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def write_fixture_content(root: Path) -> Path:
    _dump(
        root / "tracks" / "python.yaml",
        {
            "slug": "python",
            "title": "Python",
            "description": "Data-heavy Python.",
            "topics": [{"slug": "basics", "title": "Basics", "description": "Basics"}],
            "notes": ["Use generators."],
            "order": 1,
        },
    )
    _dump(
        root / "tracks" / "sql.yaml",
        {
            "slug": "sql",
            "title": "SQL",
            "description": "Analytical SQL.",
            "topics": [
                {"slug": "filtering", "title": "Filtering", "description": "Filtering"}
            ],
            "notes": ["Use window functions."],
            "order": 2,
        },
    )

    py_dir = root / "questions" / "python"
    sum_dir = py_dir / "sum-two"
    _dump(
        sum_dir / "meta.yaml",
        {
            "slug": "sum-two",
            "title": "Sum Two",
            "track": "python",
            "topic": "basics",
            "type": "coding",
            "difficulty": "beginner",
            "estimated_minutes": 5,
            "engine": "python",
            "function_name": "add",
            "parameters": [
                {"name": "a", "type": "int"},
                {"name": "b", "type": "int"},
            ],
            "return_type": "int",
            "time_complexity": "O(1)",
            "space_complexity": "O(1)",
        },
    )
    (sum_dir / "statement.md").write_text("Return the sum of two integers.", encoding="utf-8")
    (sum_dir / "approach.md").write_text("Use the + operator.", encoding="utf-8")
    (sum_dir / "hints.yaml").write_text(HINTS_YAML, encoding="utf-8")
    (sum_dir / "starter.py").write_text(
        "def add(a, b):\n    raise NotImplementedError\n", encoding="utf-8"
    )
    (sum_dir / "reference.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    cases = [
        {"name": "v1", "args": [1, 2], "expected": 3, "visible": True},
        {"name": "v2", "args": [4, 5], "expected": 9, "visible": True},
        {"name": "h1", "args": [0, 0], "expected": 0, "visible": False},
        {"name": "h2", "args": [-1, 1], "expected": 0, "visible": False},
        {"name": "h3", "args": [10, 20], "expected": 30, "visible": False},
        {"name": "h4", "args": [7, 8], "expected": 15, "visible": False},
    ]
    _dump(sum_dir / "tests.yaml", {"cases": cases})

    idem_dir = py_dir / "idempotency"
    _dump(
        idem_dir / "meta.yaml",
        {
            "slug": "idempotency",
            "title": "Idempotency",
            "track": "python",
            "topic": "basics",
            "type": "conceptual",
            "difficulty": "intermediate",
            "estimated_minutes": 4,
            "tags": ["delivery"],
        },
    )
    (idem_dir / "statement.md").write_text("Explain idempotency.", encoding="utf-8")
    (idem_dir / "answer.md").write_text("Duplicates are safe.", encoding="utf-8")

    sql_dir = root / "questions" / "sql" / "sql-count"
    _dump(
        sql_dir / "meta.yaml",
        {
            "slug": "sql-count",
            "title": "SQL Count",
            "track": "sql",
            "topic": "filtering",
            "type": "coding",
            "difficulty": "beginner",
            "estimated_minutes": 5,
            "engine": "sql",
            "time_complexity": "O(n)",
            "space_complexity": "O(1)",
        },
    )
    (sql_dir / "statement.md").write_text("Count the rows in t.", encoding="utf-8")
    (sql_dir / "approach.md").write_text("Use count(*).", encoding="utf-8")
    (sql_dir / "hints.yaml").write_text(HINTS_YAML, encoding="utf-8")
    (sql_dir / "starter.sql").write_text("-- Write a single SELECT query\n", encoding="utf-8")
    (sql_dir / "reference.sql").write_text("SELECT count(*) AS n FROM t\n", encoding="utf-8")
    base_schema = "CREATE TABLE t(i INTEGER); INSERT INTO t VALUES (1), (2);"
    _dump(
        sql_dir / "tests.yaml",
        {
            "schema": base_schema,
            "cases": [
                {"name": "v1", "expected": [[2]], "visible": True},
                {
                    "name": "v2",
                    "schema": "CREATE TABLE t(i INTEGER); INSERT INTO t VALUES (10);",
                    "expected": [[1]],
                    "visible": True,
                },
                {
                    "name": "h1",
                    "schema": "CREATE TABLE t(i INTEGER);",
                    "expected": [[0]],
                    "visible": False,
                },
                {
                    "name": "h2",
                    "schema": "CREATE TABLE t(i INTEGER); INSERT INTO t VALUES (1), (2), (3);",
                    "expected": [[3]],
                    "visible": False,
                },
                {
                    "name": "h3",
                    "schema": "CREATE TABLE t(i INTEGER); INSERT INTO t VALUES (1), (2), (3), (4);",
                    "expected": [[4]],
                    "visible": False,
                },
                {
                    "name": "h4",
                    "schema": "CREATE TABLE t(i INTEGER); INSERT INTO t VALUES (1), (2), (3), (4), (5);",
                    "expected": [[5]],
                    "visible": False,
                    "order_matters": True,
                },
            ],
        },
    )

    _dump(
        root / "quizzes" / "demo-bank.yaml",
        {
            "slug": "demo-bank",
            "title": "Demo Bank",
            "track": "python",
            "description": "Demo questions.",
            "items": [
                {
                    "id": "q1",
                    "prompt": "Which is true?",
                    "options": [
                        {"text": "A", "correct": True},
                        {"text": "B", "correct": False},
                    ],
                    "explanation": "A is right.",
                },
                {
                    "id": "q2",
                    "prompt": "Select both.",
                    "options": [
                        {"text": "A", "correct": True},
                        {"text": "B", "correct": False},
                        {"text": "C", "correct": True},
                    ],
                    "explanation": "A and C.",
                    "multi": True,
                },
            ],
        },
    )
    return root
