"""Local PySpark runner backed by the isolated subprocess helper."""

from __future__ import annotations

import json
import os
import sys
import time
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from app.de.services.pyspark_harness_source import PYSPARK_HARNESS_SOURCE
from app.shared.services.runner import (
    MAX_CODE_BYTES,
    LimitSpec,
    RunResult,
    case_status,
    parse_results_jsonl,
    run_isolated,
    runner_slot,
)

SPARK_LIMITS = LimitSpec(cpu_seconds=90, address_space_mb=None, nofile=1024, fsize_mb=64)


@dataclass(frozen=True)
class SparkCaseSpec:
    name: str
    visible: bool
    tables: dict[str, dict[str, Any]]
    call: dict[str, dict[str, Any]]
    expected: Any
    order_matters: bool = False
    function_name: str = "solve"


def find_java_home() -> Path | None:
    env_home = os.environ.get("JAVA_HOME")
    if env_home:
        candidate = Path(env_home)
        if (candidate / "bin" / "java").is_file():
            return candidate
    backend = Path(__file__).resolve().parents[3]
    for base in (
        backend / ".tools",
        backend.parent.parent / "study_DE_interviews" / ".tools",
    ):
        for candidate in sorted(base.glob("jdk-*")):
            if (candidate / "bin" / "java").is_file():
                return candidate
    return None


def _case_payload(cases: Sequence[SparkCaseSpec]) -> list[dict[str, Any]]:
    return [
        {
            "name": case.name,
            "visible": case.visible,
            "tables": case.tables,
            "call": case.call,
            "expected": case.expected,
            "order_matters": case.order_matters,
            "function_name": case.function_name,
        }
        for case in cases
    ]


class PySparkRunner:
    async def run(
        self,
        code: str,
        cases: Sequence[SparkCaseSpec],
        *,
        timeout_s: float = 120.0,
    ) -> RunResult:
        if len(code.encode("utf-8")) > MAX_CODE_BYTES:
            raise ValueError("solution code exceeds 64 KiB")
        java_home = find_java_home()
        if java_home is None:
            return RunResult(
                status="error",
                cases=[],
                duration_ms=0,
                stdout="",
                stderr="",
                fatal={
                    "fatal": "JreNotFound",
                    "message": "No Java 17 runtime found. Run `make setup-jre`.",
                },
            )
        async with runner_slot():
            started = time.perf_counter()
            outcome = await run_isolated(
                {
                    "solution.py": code,
                    "harness.py": PYSPARK_HARNESS_SOURCE,
                    "cases.json": json.dumps(_case_payload(cases), default=str),
                },
                "harness.py",
                ["results.jsonl"],
                timeout_s=timeout_s,
                env_extra={
                    "JAVA_HOME": str(java_home),
                    "SPARK_LOCAL_IP": "127.0.0.1",
                    "PYSPARK_PYTHON": sys.executable,
                    "PYSPARK_DRIVER_PYTHON": sys.executable,
                },
                limits=SPARK_LIMITS,
                temp_prefix="de-spark-",
            )
            results, fatal, output = parse_results_jsonl(
                outcome.files.get("results.jsonl", "")
            )
            status = case_status(
                outcome.returncode, outcome.timed_out, len(cases), results, fatal
            )
            return RunResult(
                status=status,
                cases=results,
                duration_ms=int((time.perf_counter() - started) * 1000),
                stdout=output.get("stdout", outcome.stdout) if output else outcome.stdout,
                stderr=output.get("stderr", outcome.stderr) if output else outcome.stderr,
                fatal=fatal,
            )
