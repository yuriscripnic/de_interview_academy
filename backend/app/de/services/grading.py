"""Map authored content into runner specs and redact hidden results."""

from __future__ import annotations

from app.config import Settings
from app.de.content.schema import Question, SparkTableArg
from app.de.services.pyspark_runner import PySparkRunner, SparkCaseSpec
from app.de.services.sql_runner import SqlCaseSpec, SqlRunner
from app.shared.services.grading import redact_for_client, run_error
from app.shared.services.runner import (
    CaseSpec,
    OperationCaseSpec,
    PythonRunner,
    RunResult,
    ScriptCaseSpec,
)


def python_specs(
    question: Question, visible_only: bool = False
) -> list[CaseSpec | OperationCaseSpec | ScriptCaseSpec]:
    if question.operations:
        class_name = question.meta.function_name or ""
        return [
            OperationCaseSpec(
                name=case.name,
                ops=case.ops,
                expected=case.expected,
                visible=case.visible,
                class_name=class_name,
            )
            for case in question.operations
            if case.visible or not visible_only
        ]
    if question.cases:
        function_name = question.meta.function_name
        return [
            CaseSpec(
                name=case.name,
                args=case.args,
                expected=case.expected,
                visible=case.visible,
                function_name=function_name,
            )
            for case in question.cases
            if case.visible or not visible_only
        ]
    specs: list[CaseSpec | OperationCaseSpec | ScriptCaseSpec] = []
    if question.visible_test_script is not None:
        specs.append(
            ScriptCaseSpec(
                name="visible",
                script_file="visible_test.py",
                script_source=question.visible_test_script,
                visible=True,
            )
        )
    if not visible_only and question.hidden_test_script is not None:
        specs.append(
            ScriptCaseSpec(
                name="hidden",
                script_file="hidden_test.py",
                script_source=question.hidden_test_script,
                visible=False,
            )
        )
    return specs


def sql_specs(question: Question, visible_only: bool = False) -> list[SqlCaseSpec]:
    tests = question.sql_tests
    if tests is None:
        return []
    return [
        SqlCaseSpec(
            name=case.name,
            schema=case.schema if case.schema is not None else tests.schema,
            expected=case.expected,
            visible=case.visible,
            order_matters=case.order_matters,
        )
        for case in tests.cases
        if case.visible or not visible_only
    ]


def spark_specs(question: Question, visible_only: bool = False) -> list[SparkCaseSpec]:
    tests = question.spark_tests
    if tests is None:
        return []
    function_name = question.meta.function_name or "solve"
    specs: list[SparkCaseSpec] = []
    for case in tests.cases:
        if visible_only and not case.visible:
            continue
        called_tables: dict[str, dict[str, object]] = {}
        call_payload: dict[str, dict[str, object]] = {}
        for param, arg in case.call.items():
            if isinstance(arg, SparkTableArg):
                call_payload[param] = {"table": arg.table}
                table = tests.tables[arg.table]
                called_tables[arg.table] = {
                    "schema": [list(column) for column in table.schema],
                    "rows": table.rows,
                }
            else:
                call_payload[param] = {"value": arg.value}
        specs.append(
            SparkCaseSpec(
                name=case.name,
                visible=case.visible,
                tables=called_tables,
                call=call_payload,
                expected=case.expected,
                order_matters=case.order_matters,
                function_name=function_name,
            )
        )
    return specs


async def run_question(
    question: Question,
    code: str,
    settings: Settings,
    *,
    visible_only: bool,
) -> RunResult:
    meta = question.meta
    if meta.type != "coding":
        raise ValueError("question is not a coding question")
    if meta.engine == "python":
        return await PythonRunner().run(
            code,
            python_specs(question, visible_only=visible_only),
            timeout_s=settings.runner_timeout_s,
        )
    if meta.engine == "sql":
        return await SqlRunner().run(
            code,
            sql_specs(question, visible_only=visible_only),
            timeout_s=settings.sql_runner_timeout_s,
        )
    if meta.engine == "pyspark":
        return await PySparkRunner().run(
            code,
            spark_specs(question, visible_only=visible_only),
            timeout_s=settings.pyspark_timeout_s,
        )
    raise ValueError(f"unsupported engine: {meta.engine}")



__all__ = [
    "python_specs",
    "redact_for_client",
    "run_error",
    "run_question",
    "spark_specs",
    "sql_specs",
]
