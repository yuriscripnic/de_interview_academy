from pathlib import Path

import pytest
import yaml

from app.de.content.registry import ContentError, ContentRegistry, load_content

HINTS_YAML = "hints:\n" + "".join(
    f"- level: {level}\n  text: hint {level}\n" for level in range(1, 5)
)


def _dump(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def _write_track(root: Path, slug: str = "python", topics: list[dict] | None = None) -> None:
    topics = topics or [{"slug": "basics", "title": "Basics", "description": "Basics"}]
    _dump(
        root / "tracks" / f"{slug}.yaml",
        {
            "slug": slug,
            "title": slug.title(),
            "description": f"{slug} track",
            "topics": topics,
            "notes": ["note"],
            "order": 1,
        },
    )


def _coding_meta(track: str = "python", slug: str = "sum-two", **extra) -> dict:
    meta = {
        "slug": slug,
        "title": "Sum two",
        "track": track,
        "topic": "basics",
        "type": "coding",
        "difficulty": "beginner",
        "estimated_minutes": 5,
        "engine": "python",
        "function_name": "add",
        "parameters": [{"name": "a", "type": "int"}, {"name": "b", "type": "int"}],
        "return_type": "int",
        "time_complexity": "O(1)",
        "space_complexity": "O(1)",
    }
    meta.update(extra)
    return meta


def _cases_yaml(visible: int = 2, hidden: int = 4) -> dict:
    cases = []
    for index in range(visible):
        cases.append(
            {"name": f"v{index}", "args": [index, 1], "expected": index + 1, "visible": True}
        )
    for index in range(hidden):
        cases.append(
            {"name": f"h{index}", "args": [index + 2, 3], "expected": index + 5, "visible": False}
        )
    return {"cases": cases}


def write_python_cases(root: Path, slug: str = "sum-two", track: str = "python") -> Path:
    folder = root / "questions" / track / slug
    _dump(folder / "meta.yaml", _coding_meta(track=track, slug=slug))
    (folder / "statement.md").write_text("Add two numbers.", encoding="utf-8")
    (folder / "approach.md").write_text("Use +.", encoding="utf-8")
    (folder / "hints.yaml").write_text(HINTS_YAML, encoding="utf-8")
    (folder / "starter.py").write_text("def add(a, b):\n    raise NotImplementedError\n")
    (folder / "reference.py").write_text("def add(a, b):\n    return a + b\n")
    _dump(folder / "tests.yaml", _cases_yaml())
    return folder


def write_sql(root: Path, slug: str = "sql-count", track: str = "sql") -> Path:
    _write_track(root, track)
    folder = root / "questions" / track / slug
    _dump(
        folder / "meta.yaml",
        _coding_meta(
            track=track, slug=slug, engine="sql", function_name=None,
            parameters=[], return_type=None,
        ),
    )
    (folder / "statement.md").write_text("Count rows.", encoding="utf-8")
    (folder / "hints.yaml").write_text(HINTS_YAML, encoding="utf-8")
    (folder / "starter.sql").write_text("SELECT count(*) FROM t\n")
    (folder / "reference.sql").write_text("SELECT count(*) AS n FROM t\n")
    schema = "CREATE TABLE t(i INTEGER); INSERT INTO t VALUES (1), (2);"
    cases = []
    for index in range(2):
        cases.append(
            {
                "name": f"v{index}",
                "expected": [[2 if index == 0 else 3]],
                "visible": True,
                "order_matters": False,
                "schema": schema if index == 0 else f"{schema} INSERT INTO t VALUES (3);",
            }
        )
    for index in range(4):
        cases.append(
            {
                "name": f"h{index}",
                "expected": [[index + 1]],
                "visible": False,
                "order_matters": True,
                "schema": schema,
            }
        )
    _dump(folder / "tests.yaml", {"schema": schema, "cases": cases})
    return folder


def write_spark(root: Path, slug: str = "spark-count", track: str = "pyspark") -> Path:
    _write_track(root, track)
    folder = root / "questions" / track / slug
    _dump(
        folder / "meta.yaml",
        _coding_meta(
            track=track, slug=slug, engine="pyspark", function_name="solve",
            parameters=[
                {"name": "spark", "type": "SparkSession"},
                {"name": "df", "type": "DataFrame"},
            ],
        ),
    )
    (folder / "statement.md").write_text("Return the frame.", encoding="utf-8")
    (folder / "hints.yaml").write_text(HINTS_YAML, encoding="utf-8")
    (folder / "starter.py").write_text("def solve(spark, df):\n    raise NotImplementedError\n")
    (folder / "reference.py").write_text("def solve(spark, df):\n    return df\n")
    cases = []
    for index in range(2):
        cases.append(
            {
                "name": f"v{index}",
                "call": {"df": {"table": "t"}},
                "expected": [[index + 1]],
                "visible": True,
            }
        )
    for index in range(4):
        cases.append(
            {
                "name": f"h{index}",
                "call": {"df": {"table": "t"}},
                "expected": [[index]],
                "visible": False,
            }
        )
    _dump(
        folder / "tests.yaml",
        {"tables": {"t": {"schema": [["i", "INT"]], "rows": [[1]]}}, "cases": cases},
    )
    return folder


def write_conceptual(root: Path, slug: str = "idempotency", track: str = "python") -> Path:
    folder = root / "questions" / track / slug
    _dump(
        folder / "meta.yaml",
        {
            "slug": slug, "title": "Idempotency", "track": track, "topic": "basics",
            "type": "conceptual", "difficulty": "intermediate",
            "estimated_minutes": 4, "tags": ["delivery"],
        },
    )
    (folder / "statement.md").write_text("Explain idempotency.", encoding="utf-8")
    (folder / "answer.md").write_text("At-least-once means duplicates.", encoding="utf-8")
    return folder


def write_quiz(root: Path, slug: str = "demo-bank", track: str = "python") -> Path:
    path = root / "quizzes" / f"{slug}.yaml"
    _dump(
        path,
        {
            "slug": slug, "title": "Demo Bank", "track": track,
            "description": "Demo questions.",
            "items": [
                {
                    "id": "q1", "prompt": "One?",
                    "options": [
                        {"text": "A", "correct": True},
                        {"text": "B", "correct": False},
                    ],
                    "explanation": "A is right.",
                },
                {
                    "id": "q2", "prompt": "Two?",
                    "options": [
                        {"text": "A", "correct": False},
                        {"text": "B", "correct": True},
                    ],
                    "explanation": "B is right.",
                },
            ],
        },
    )
    return path


def write_valid_content(root: Path) -> Path:
    _write_track(root)
    write_python_cases(root)
    write_conceptual(root)
    write_quiz(root, track="python")
    return root


def test_load_content_reads_tracks_questions_and_quizzes(tmp_path):
    root = write_valid_content(tmp_path)
    bundle = load_content(root)
    registry = ContentRegistry(bundle)
    assert registry.track("python").title == "Python"
    assert registry.question("sum-two").meta.engine == "python"
    assert registry.question("idempotency").answer is not None
    assert registry.quiz_bank("demo-bank").title == "Demo Bank"
    track_questions = registry.questions_for_track("python")
    assert {question.meta.slug for question in track_questions} == {"sum-two", "idempotency"}
    assert [bank.slug for bank in registry.quiz_banks()] == ["demo-bank"]
    with pytest.raises(KeyError):
        registry.track("missing")
    with pytest.raises(KeyError):
        registry.question("missing")
    with pytest.raises(KeyError):
        registry.quiz_bank("missing")


def test_rejects_unknown_track_or_topic_on_question(tmp_path):
    root = write_valid_content(tmp_path)
    meta_path = root / "questions" / "python" / "sum-two" / "meta.yaml"
    meta = yaml.safe_load(meta_path.read_text())
    meta["track"] = "nope"
    _dump(meta_path, meta)
    with pytest.raises(ContentError):
        load_content(root)

    root2 = write_valid_content(tmp_path / "two")
    meta_path = root2 / "questions" / "python" / "sum-two" / "meta.yaml"
    meta = yaml.safe_load(meta_path.read_text())
    meta["topic"] = "unknown-topic"
    _dump(meta_path, meta)
    with pytest.raises(ContentError):
        load_content(root2)


def test_rejects_coding_question_without_hints_1_to_4(tmp_path):
    root = write_valid_content(tmp_path)
    hints_path = root / "questions" / "python" / "sum-two" / "hints.yaml"
    hints_path.write_text(
        "hints:\n"
        + "".join(f"- level: {level}\n  text: hint {level}\n" for level in (1, 2, 3))
    )
    with pytest.raises(ContentError):
        load_content(root)

    hints_path.write_text(
        "hints:\n"
        + "".join(f"- level: {level}\n  text: hint {level}\n" for level in (1, 2, 2, 3))
    )
    with pytest.raises(ContentError):
        load_content(root)


def test_python_question_requires_exactly_one_mode(tmp_path):
    root = write_valid_content(tmp_path)
    folder = root / "questions" / "python" / "sum-two"
    (folder / "visible_test.py").write_text("assert solution.add(1, 1) == 2\n")
    (folder / "hidden_test.py").write_text("assert solution.add(2, 2) == 4\n")
    with pytest.raises(ContentError):
        load_content(root)

    (folder / "tests.yaml").unlink()
    bundle = load_content(root)
    assert bundle.questions["sum-two"].visible_test_script is not None

    (folder / "hidden_test.py").unlink()
    with pytest.raises(ContentError):
        load_content(root)


def test_python_operations_mode_is_accepted(tmp_path):
    root = write_valid_content(tmp_path)
    folder = root / "questions" / "python" / "sum-two"
    (folder / "tests.yaml").unlink()
    ops_cases = [
        {"name": "ops visible", "ops": [["Adder", 2], ["add", 3]], "expected": [None, 5], "visible": True},
        {"name": "ops visible 2", "ops": [["Adder", 1], ["add", 1]], "expected": [None, 2], "visible": True},
    ]
    for index in range(4):
        ops_cases.append(
            {
                "name": f"ops hidden {index}",
                "ops": [["Adder", index], ["add", 1]],
                "expected": [None, index + 1],
                "visible": False,
            }
        )
    _dump(folder / "tests.yaml", {"operations": ops_cases})
    bundle = load_content(root)
    assert len(bundle.questions["sum-two"].operations) == 6


@pytest.mark.parametrize("engine", ["python", "sql", "spark"])
def test_rejects_fewer_than_two_visible_or_four_hidden_cases(tmp_path, engine):
    root = tmp_path
    if engine == "python":
        _write_track(root)
        folder = write_python_cases(root)
        _dump(folder / "tests.yaml", _cases_yaml(visible=1, hidden=4))
    elif engine == "sql":
        folder = write_sql(root)
        data = yaml.safe_load((folder / "tests.yaml").read_text())
        data["cases"][0]["visible"] = False
        _dump(folder / "tests.yaml", data)
    else:
        folder = write_spark(root)
        data = yaml.safe_load((folder / "tests.yaml").read_text())
        data["cases"][0]["visible"] = False
        _dump(folder / "tests.yaml", data)
    with pytest.raises(ContentError):
        load_content(root)

    root2 = tmp_path / "hidden"
    if engine == "python":
        _write_track(root2)
        folder = write_python_cases(root2)
        _dump(folder / "tests.yaml", _cases_yaml(visible=2, hidden=3))
    elif engine == "sql":
        folder = write_sql(root2)
        data = yaml.safe_load((folder / "tests.yaml").read_text())
        data["cases"] = data["cases"][:-1]
        _dump(folder / "tests.yaml", data)
    else:
        folder = write_spark(root2)
        data = yaml.safe_load((folder / "tests.yaml").read_text())
        data["cases"] = data["cases"][:-1]
        _dump(folder / "tests.yaml", data)
    with pytest.raises(ContentError):
        load_content(root2)


def test_operations_case_expected_length_matches_ops_and_first_expected_is_null(tmp_path):
    root = write_valid_content(tmp_path)
    _write_track(root)
    folder = root / "questions" / "python" / "sum-two"
    (folder / "tests.yaml").unlink()
    base = {"ops": [["Adder", 1], ["add", 2]], "expected": [None, 3]}
    cases = [dict(base, name=f"o{index}", visible=index < 2, expected=[None, 3]) for index in range(6)]
    cases[0]["expected"] = [None]
    _dump(folder / "tests.yaml", {"operations": cases})
    with pytest.raises(ContentError):
        load_content(root)

    cases[0]["expected"] = [0, 3]
    _dump(folder / "tests.yaml", {"operations": cases})
    with pytest.raises(ContentError):
        load_content(root)


def test_sql_tests_require_schema_and_rows_as_lists(tmp_path):
    root = tmp_path
    folder = write_sql(root)
    data = yaml.safe_load((folder / "tests.yaml").read_text())
    del data["schema"]
    _dump(folder / "tests.yaml", data)
    with pytest.raises(ContentError):
        load_content(root)

    root2 = tmp_path / "rows"
    folder = write_sql(root2)
    data = yaml.safe_load((folder / "tests.yaml").read_text())
    data["cases"][0]["expected"] = [1, 2]
    _dump(folder / "tests.yaml", data)
    with pytest.raises(ContentError):
        load_content(root2)


def test_spark_call_args_must_reference_declared_tables_or_scalars(tmp_path):
    root = tmp_path
    folder = write_spark(root)
    data = yaml.safe_load((folder / "tests.yaml").read_text())
    data["cases"][0]["call"] = {"df": {"table": "missing"}}
    _dump(folder / "tests.yaml", data)
    with pytest.raises(ContentError):
        load_content(root)

    data["cases"][0]["call"] = {"df": {"table": "t"}, "other": {"value": 1}}
    _dump(folder / "tests.yaml", data)
    with pytest.raises(ContentError):
        load_content(root)

    data["cases"][0]["call"] = {"df": {"table": "t"}}
    _dump(folder / "tests.yaml", data)
    assert load_content(root).questions["spark-count"].meta.engine == "pyspark"

    meta_path = folder / "meta.yaml"
    meta = yaml.safe_load(meta_path.read_text())
    meta["parameters"].append({"name": "n", "type": "int"})
    _dump(meta_path, meta)
    data["cases"][0]["call"] = {"df": {"table": "t"}, "n": {"value": 2}}
    _dump(folder / "tests.yaml", data)
    assert load_content(root).questions["spark-count"].spark_tests is not None


def test_conceptual_question_requires_answer_and_no_engine_or_tests(tmp_path):
    root = write_valid_content(tmp_path)
    folder = root / "questions" / "python" / "idempotency"
    (folder / "answer.md").unlink()
    with pytest.raises(ContentError):
        load_content(root)

    (folder / "answer.md").write_text("Answer.", encoding="utf-8")
    meta_path = folder / "meta.yaml"
    meta = yaml.safe_load(meta_path.read_text())
    meta["engine"] = "python"
    _dump(meta_path, meta)
    with pytest.raises(ContentError):
        load_content(root)

    meta.pop("engine")
    _dump(meta_path, meta)
    (folder / "reference.py").write_text("x = 1\n", encoding="utf-8")
    with pytest.raises(ContentError):
        load_content(root)

    (folder / "reference.py").unlink()
    (folder / "hints.yaml").write_text(HINTS_YAML, encoding="utf-8")
    with pytest.raises(ContentError):
        load_content(root)

    (folder / "hints.yaml").unlink()
    (folder / "tests.yaml").write_text("cases: []\n", encoding="utf-8")
    with pytest.raises(ContentError):
        load_content(root)


def test_quiz_bank_requires_two_options_and_correct_count(tmp_path):
    root = write_valid_content(tmp_path)
    quiz_path = root / "quizzes" / "demo-bank.yaml"
    bank = yaml.safe_load(quiz_path.read_text())

    bank["items"][0]["options"] = [{"text": "A", "correct": True}]
    _dump(quiz_path, bank)
    with pytest.raises(ContentError):
        load_content(root)

    bank["items"][0]["options"] = [
        {"text": "A", "correct": True},
        {"text": "B", "correct": True},
    ]
    _dump(quiz_path, bank)
    with pytest.raises(ContentError):
        load_content(root)

    bank["items"][0]["options"] = [
        {"text": "A", "correct": False},
        {"text": "B", "correct": False},
    ]
    _dump(quiz_path, bank)
    with pytest.raises(ContentError):
        load_content(root)

    bank["items"][0]["multi"] = True
    bank["items"][0]["options"] = [
        {"text": "A", "correct": True},
        {"text": "B", "correct": False},
    ]
    _dump(quiz_path, bank)
    assert len(load_content(root).quizzes["demo-bank"].items) == 2

    bank["items"][1]["id"] = "q1"
    _dump(quiz_path, bank)
    with pytest.raises(ContentError):
        load_content(root)


def test_rejects_slug_mismatch_with_directory_or_filename(tmp_path):
    root = write_valid_content(tmp_path)
    meta_path = root / "questions" / "python" / "sum-two" / "meta.yaml"
    meta = yaml.safe_load(meta_path.read_text())
    meta["slug"] = "other-slug"
    _dump(meta_path, meta)
    with pytest.raises(ContentError):
        load_content(root)

    root2 = write_valid_content(tmp_path / "two")
    track_path = root2 / "tracks" / "python.yaml"
    track = yaml.safe_load(track_path.read_text())
    track["slug"] = "other"
    _dump(track_path, track)
    with pytest.raises(ContentError):
        load_content(root2)

    root3 = write_valid_content(tmp_path / "three")
    quiz_path = root3 / "quizzes" / "demo-bank.yaml"
    bank = yaml.safe_load(quiz_path.read_text())
    bank["slug"] = "other"
    _dump(quiz_path, bank)
    with pytest.raises(ContentError):
        load_content(root3)
