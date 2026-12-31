"""Shared result redaction and error helpers."""

from collections.abc import Sequence

from app.shared.schemas.run import CaseOut, RunErrorOut
from app.shared.services.runner import CaseResult, RunResult


def redact_for_client(results: Sequence[CaseResult]) -> list[CaseOut]:
    return [
        CaseOut(
            name=result.name,
            visible=result.visible,
            passed=result.passed,
            duration_ms=result.duration_ms,
            error_type=result.error_type,
            error_message=result.error_message if result.visible else None,
            expected=result.expected if result.visible else None,
            actual=result.actual if result.visible else None,
            traceback=result.traceback if result.visible else None,
            stdout=result.stdout if result.visible else "",
            stderr=result.stderr if result.visible else "",
        )
        for result in results
    ]


def run_error(result: RunResult) -> RunErrorOut | None:
    if result.fatal is not None:
        raw_traceback = result.fatal.get("traceback")
        return RunErrorOut(
            type=str(result.fatal.get("fatal", "Error")),
            message=str(result.fatal.get("message", "The runner failed.")),
            traceback=(
                str(raw_traceback) if raw_traceback is not None else None
            ),
        )
    if result.status == "error" and not any(
        case.error_type for case in result.cases
    ):
        return RunErrorOut(
            type="Error",
            message="The runner exited without producing results.",
        )
    return None
