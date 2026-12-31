"""DuckDB SQL runner backed by the isolated subprocess helper."""

from __future__ import annotations

import json
import time
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from app.de.services.sql_harness_source import SQL_HARNESS_SOURCE
from app.shared.services.runner import (
    MAX_CODE_BYTES,
    LimitSpec,
    RunResult,
    case_status,
    parse_results_jsonl,
    run_isolated,
    runner_slot,
)

SQL_LIMITS = LimitSpec(cpu_seconds=8, address_space_mb=None, nofile=64, fsize_mb=1)


@dataclass(frozen=True)
class SqlCaseSpec:
    name: str
    schema: str
    expected: list[list[Any]]
    visible: bool
    order_matters: bool = False


def _case_payload(cases: Sequence[SqlCaseSpec]) -> list[dict[str, Any]]:
    return [
        {
            "name": case.name,
            "schema": case.schema,
            "expected": case.expected,
            "visible": case.visible,
            "order_matters": case.order_matters,
        }
        for case in cases
    ]


class SqlRunner:
    async def run(
        self,
        code: str,
        cases: Sequence[SqlCaseSpec],
        *,
        timeout_s: float = 15.0,
    ) -> RunResult:
        if len(code.encode("utf-8")) > MAX_CODE_BYTES:
            raise ValueError("solution code exceeds 64 KiB")
        async with runner_slot():
            started = time.perf_counter()
            outcome = await run_isolated(
                {
                    "solution.sql": code,
                    "harness.py": SQL_HARNESS_SOURCE,
                    "cases.json": json.dumps(_case_payload(cases), default=str),
                },
                "harness.py",
                ["results.jsonl"],
                timeout_s=timeout_s,
                limits=SQL_LIMITS,
                temp_prefix="de-sql-",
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
