from app.config import Settings
from app.de.content.schema import (
    Hint,
    OperationCase,
    ParameterSpec,
    Question,
    QuestionMeta,
    SparkTable,
    SparkTableArg,
    SparkTestCase,
    SparkTests,
    SparkValueArg,
    SqlTestCase,
    SqlTests,
)
from app.de.content.schema import TestCase as ContentTestCase
from app.de.services.grading import (
    python_specs,
    redact_for_client,
    run_error,
    run_question,
    spark_specs,
    sql_specs,
)
from app.de.services.pyspark_runner import PySparkRunner
from app.de.services.sql_runner import SqlRunner
from app.shared.services.runner import (
    CaseResult,
    CaseSpec,
    OperationCaseSpec,
    PythonRunner,
    RunResult,
    ScriptCaseSpec,
)


def _meta(engine: str, **extra) -> QuestionMeta:
    data = {
        "slug": "q",
        "title": "Q",
        "track": engine if engine in {"python", "sql", "pyspark"} else "python",
        "topic": "basics",
        "type": "coding",
        "difficulty": "beginner",
        "estimated_minutes": 5,
        "engine": engine,
    }
    data.update(extra)
    return QuestionMeta.model_validate(data)


def _hints() -> list[Hint]:
    return [Hint(level=level, text=f"hint {level}") for level in range(1, 5)]


def test_python_specs_choose_mode_and_respect_visible_only():
    meta = _meta("python", function_name="add", parameters=[ParameterSpec(name="a", type="int")])
    q_cases = Question(
        meta=meta,
        statement="s",
        hints=_hints(),
        starter_code="s",
        reference_code="r",
        cases=[
            ContentTestCase(name="v1", args=[1], expected=1, visible=True),
            ContentTestCase(name="v2", args=[2], expected=2, visible=True),
            ContentTestCase(name="h1", args=[3], expected=3, visible=False),
        ],
    )
    specs = python_specs(q_cases)
    assert [spec.name for spec in specs] == ["v1", "v2", "h1"]
    assert all(isinstance(spec, CaseSpec) and spec.function_name == "add" for spec in specs)
    assert [spec.name for spec in python_specs(q_cases, visible_only=True)] == ["v1", "v2"]

    q_ops = Question(
        meta=_meta("python", function_name="LRU"),
        statement="s",
        hints=_hints(),
        starter_code="s",
        reference_code="r",
        operations=[
            OperationCase(name="ops", ops=[["LRU", 2], ["get", 1]], expected=[None, 1], visible=True)
        ],
    )
    ops_specs = python_specs(q_ops)
    assert len(ops_specs) == 1
    assert isinstance(ops_specs[0], OperationCaseSpec)
    assert ops_specs[0].class_name == "LRU"

    q_scripts = Question(
        meta=_meta("python"),
        statement="s",
        hints=_hints(),
        starter_code="s",
        reference_code="r",
        visible_test_script="assert True",
        hidden_test_script="assert False",
    )
    script_specs = python_specs(q_scripts)
    assert [spec.script_file for spec in script_specs] == ["visible_test.py", "hidden_test.py"]
    assert [spec.visible for spec in script_specs] == [True, False]
    assert all(isinstance(spec, ScriptCaseSpec) for spec in script_specs)
    visible_only = python_specs(q_scripts, visible_only=True)
    assert [spec.script_file for spec in visible_only] == ["visible_test.py"]


def test_sql_specs_inherit_or_override_schema():
    q = Question(
        meta=_meta("sql"),
        statement="s",
        hints=_hints(),
        starter_code="s",
        reference_code="r",
        sql_tests=SqlTests(
            schema="CREATE TABLE t(i INT)",
            cases=[
                SqlTestCase(name="inherit", expected=[[1]], visible=True),
                SqlTestCase(
                    name="override", expected=[[2]], visible=False, order_matters=True,
                    schema="CREATE TABLE t(i INT); INSERT INTO t VALUES (2)",
                ),
            ],
        ),
    )
    specs = sql_specs(q)
    assert [spec.schema for spec in specs] == [
        "CREATE TABLE t(i INT)",
        "CREATE TABLE t(i INT); INSERT INTO t VALUES (2)",
    ]
    assert specs[1].order_matters is True
    assert [spec.name for spec in sql_specs(q, visible_only=True)] == ["inherit"]


def test_spark_specs_include_only_called_tables_and_scalar_args():
    q = Question(
        meta=_meta("pyspark", function_name="solve"),
        statement="s",
        hints=_hints(),
        starter_code="s",
        reference_code="r",
        spark_tests=SparkTests(
            tables={
                "employees": SparkTable(schema=[("id", "INT")], rows=[[1]]),
                "unused": SparkTable(schema=[("id", "INT")], rows=[[9]]),
            },
            cases=[
                SparkTestCase(
                    name="v",
                    call={"df": SparkTableArg(table="employees"), "n": SparkValueArg(value=2)},
                    expected=[[1]],
                    visible=True,
                ),
                SparkTestCase(
                    name="h",
                    call={"df": SparkTableArg(table="employees")},
                    expected=[[2]],
                    visible=False,
                ),
            ],
        ),
    )
    specs = spark_specs(q)
    assert len(specs) == 2
    assert specs[0].function_name == "solve"
    assert specs[0].tables == {"employees": {"schema": [["id", "INT"]], "rows": [[1]]}}
    assert specs[0].call == {"df": {"table": "employees"}, "n": {"value": 2}}
    assert specs[1].tables == {"employees": {"schema": [["id", "INT"]], "rows": [[1]]}}
    assert [spec.name for spec in spark_specs(q, visible_only=True)] == ["v"]


async def test_run_question_dispatches_engine_with_its_timeout(monkeypatch):
    settings = Settings(
        _env_file=None,
        runner_timeout_s=1.5,
        sql_runner_timeout_s=2.5,
        pyspark_timeout_s=3.5,
    )
    calls: list[tuple[str, float]] = []
    passed = RunResult(status="passed", cases=[], duration_ms=0, stdout="", stderr="")

    def make_fake(label):
        async def fake(self, code, cases, *, timeout_s=8.0):
            calls.append((label, timeout_s))
            return passed
        return fake

    monkeypatch.setattr(PythonRunner, "run", make_fake("python"))
    monkeypatch.setattr(SqlRunner, "run", make_fake("sql"))
    monkeypatch.setattr(PySparkRunner, "run", make_fake("pyspark"))

    py_q = Question(
        meta=_meta("python", function_name="add"), statement="s", hints=_hints(),
        starter_code="s", reference_code="r",
        cases=[ContentTestCase(name="v", args=[1], expected=1, visible=True)],
    )
    sql_q = Question(
        meta=_meta("sql"), statement="s", hints=_hints(), starter_code="s",
        reference_code="r",
        sql_tests=SqlTests(schema="select 1", cases=[
            SqlTestCase(name="v", expected=[[1]], visible=True)
        ]),
    )
    spark_q = Question(
        meta=_meta("pyspark", function_name="solve"), statement="s", hints=_hints(),
        starter_code="s", reference_code="r",
        spark_tests=SparkTests(tables={"t": SparkTable(schema=[("i", "INT")], rows=[[1]])},
            cases=[SparkTestCase(name="v", call={"df": SparkTableArg(table="t")},
                expected=[[1]], visible=True)]),
    )
    await run_question(py_q, "code", settings, visible_only=False)
    await run_question(sql_q, "code", settings, visible_only=False)
    await run_question(spark_q, "code", settings, visible_only=False)
    assert calls == [("python", 1.5), ("sql", 2.5), ("pyspark", 3.5)]


def test_redact_hides_hidden_details_for_every_engine():
    hidden = [
        CaseResult(
            name=f"{engine}-hidden", visible=False, passed=False, duration_ms=1,
            error_type="ValueError", error_message="secret expected 42",
            expected=42, actual=41, traceback="Traceback secret",
        )
        for engine in ("python", "sql", "pyspark")
    ]
    visible = {
        "name": "visible", "visible": True, "passed": False, "duration_ms": 2,
        "error_type": "ValueError", "error_message": "visible msg",
        "expected": 5, "actual": 4, "traceback": "visible tb",
    }
    redacted = redact_for_client([*hidden, CaseResult(**visible)])
    for item in redacted[:-1]:
        assert item.visible is False
        assert item.error_type == "ValueError"
        assert item.error_message is None
        assert item.expected is None
        assert item.actual is None
        assert item.traceback is None
    shown = redacted[-1]
    assert shown.visible is True
    assert shown.error_message == "visible msg"
    assert shown.expected == 5
    assert shown.actual == 4
    assert shown.traceback == "visible tb"


def test_run_error_maps_fatal_and_silent_error():
    fatal = RunResult(
        status="error", cases=[], duration_ms=0, stdout="", stderr="",
        fatal={"fatal": "JreNotFound", "message": "No Java", "traceback": "tb"},
    )
    error = run_error(fatal)
    assert error is not None
    assert error.type == "JreNotFound"
    assert error.message == "No Java"
    assert error.traceback == "tb"

    no_tb = RunResult(
        status="error", cases=[], duration_ms=0, stdout="", stderr="",
        fatal={"fatal": "Boom", "message": "bad"},
    )
    assert run_error(no_tb).traceback is None

    silent = RunResult(status="error", cases=[], duration_ms=0, stdout="", stderr="")
    silent_error = run_error(silent)
    assert silent_error is not None
    assert silent_error.type == "Error"
    assert silent_error.message == "The runner exited without producing results."

    failed = RunResult(
        status="failed", cases=[CaseResult(name="c", visible=True, passed=False, duration_ms=1)],
        duration_ms=1, stdout="", stderr="",
    )
    assert run_error(failed) is None

    case_error = RunResult(
        status="error",
        cases=[CaseResult(name="c", visible=True, passed=False, duration_ms=1, error_type="ValueError")],
        duration_ms=1, stdout="", stderr="",
    )
    assert run_error(case_error) is None


async def test_run_question_rejects_conceptual_question():
    q = Question(
        meta=QuestionMeta(
            slug="q", title="Q", track="python", topic="basics", type="conceptual",
            difficulty="beginner", estimated_minutes=5,
        ),
        statement="s",
        answer="a",
    )
    try:
        await run_question(q, "code", Settings(_env_file=None), visible_only=False)
    except ValueError:
        return
    raise AssertionError("expected ValueError")
