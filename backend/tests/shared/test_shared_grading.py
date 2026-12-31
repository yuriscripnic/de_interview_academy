from app.shared.services.grading import redact_for_client, run_error
from app.shared.services.runner import CaseResult, RunResult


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


def test_redact_blanks_hidden_stdout_and_stderr():
    hidden = CaseResult(
        name="hidden", visible=False, passed=False, duration_ms=1,
        stdout="secret stdout", stderr="secret stderr",
    )
    visible = CaseResult(
        name="visible", visible=True, passed=True, duration_ms=1,
        stdout="visible out", stderr="visible err",
    )
    redacted = redact_for_client([hidden, visible])
    assert redacted[0].stdout == ""
    assert redacted[0].stderr == ""
    assert redacted[1].stdout == "visible out"
    assert redacted[1].stderr == "visible err"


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
