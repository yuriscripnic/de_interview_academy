from datetime import UTC
from pathlib import Path

from content_fixtures import write_fixture_content

from app.de.content.registry import ContentRegistry, load_content
from app.de.models import DeBase
from app.de.services.progress import ProgressService
from app.de.services.tutor import TutorService
from app.shared.db.session import create_engine, init_db, session_factory
from app.shared.services.runner import CaseResult, RunResult
from app.shared.services.tutor_providers import DisabledProvider


async def make_service(tmp_path: Path, provider=None):
    content_dir = tmp_path / "content"
    write_fixture_content(content_dir)
    content = ContentRegistry(load_content(content_dir))
    db_path = tmp_path / "db.sqlite"
    engine = create_engine(db_path)
    await init_db(db_path, engine=engine, base=DeBase)
    progress = ProgressService(content, session_factory(db_path, engine=engine), UTC)
    service = TutorService(content, progress, provider or DisabledProvider())
    return service, progress, engine


class CapturingProvider:
    def __init__(self) -> None:
        self.system = ""
        self.messages: list[dict[str, str]] = []

    async def stream(self, system, messages):
        self.system = system
        self.messages = messages
        yield "ok"


def failed_result_with_secrets() -> RunResult:
    return RunResult(
        status="failed",
        cases=[
            CaseResult(
                name="v1", visible=True, passed=False, duration_ms=1,
                expected=14, actual=7, error_message="VISIBLE-MSG",
            ),
            CaseResult(
                name="h1", visible=False, passed=False, duration_ms=1,
                expected="SECRET-HIDDEN-EXPECTED", actual="SECRET-HIDDEN-ACTUAL",
                error_message="SECRET-HIDDEN-ERROR",
            ),
        ],
        duration_ms=2,
        stdout="",
        stderr="",
    )


async def test_tutor_context_excludes_hidden_tests_and_unrevealed_reference(tmp_path):
    service, progress, engine = await make_service(tmp_path)
    question = service.content.question("sum-two")
    await progress.record_submission(
        question, "def add(a, b):\n    return 7\n", "run", failed_result_with_secrets()
    )

    context = await service.build_context("sum-two", code="def add(a, b): pass")
    system = context.system
    assert "Return the sum of two integers." in system
    assert "hint 1" not in system
    assert "def add(a, b):\n    return a + b" not in system
    assert "Use the + operator." not in system
    assert "SECRET-HIDDEN-EXPECTED" not in system
    assert "SECRET-HIDDEN-ACTUAL" not in system
    assert "SECRET-HIDDEN-ERROR" not in system
    assert "VISIBLE-MSG" not in system
    assert "run failed 0/2" in system

    await progress.reveal_hint("sum-two", 1)
    system = (await service.build_context("sum-two")).system
    assert "hint 1" in system
    assert "hint 2" not in system
    assert "def add(a, b):\n    return a + b" not in system
    assert "Use the + operator." not in system

    for level in (2, 3, 4):
        await progress.reveal_hint("sum-two", level)
    system = (await service.build_context("sum-two")).system
    assert all(f"hint {level}" in system for level in range(1, 5))
    assert "def add(a, b):\n    return a + b" not in system
    assert "Use the + operator." not in system

    await progress.reveal_hint("sum-two", 5)
    system = (await service.build_context("sum-two")).system
    assert "def add(a, b):\n    return a + b" in system
    assert "Use the + operator." in system
    await engine.dispose()


async def test_tutor_context_excludes_conceptual_answer_until_revealed(tmp_path):
    service, progress, engine = await make_service(tmp_path)
    system = (await service.build_context("idempotency")).system
    assert "Explain idempotency." in system
    assert "Duplicates are safe." not in system
    await progress.reveal_concept("idempotency")
    system = (await service.build_context("idempotency")).system
    assert "Duplicates are safe." in system
    await engine.dispose()


async def test_passing_submit_unlocks_approach_in_context(tmp_path):
    service, progress, engine = await make_service(tmp_path)
    question = service.content.question("sum-two")
    passed = RunResult(
        status="passed",
        cases=[CaseResult(name="v", visible=True, passed=True, duration_ms=1)],
        duration_ms=1,
        stdout="",
        stderr="",
    )
    await progress.record_submission(question, "def add(a, b):\n    return a + b\n", "submit", passed)
    system = (await service.build_context("sum-two")).system
    assert "Use the + operator." in system
    assert "def add(a, b):\n    return a + b" not in system
    await engine.dispose()


async def test_debrief_uses_submitted_code_and_unknown_attempt_is_error(tmp_path):
    provider = CapturingProvider()
    service, progress, engine = await make_service(tmp_path, provider)
    question = service.content.question("sum-two")
    outcome = await progress.record_submission(
        question, "SUBMITTED-CODE", "submit", failed_result_with_secrets()
    )
    chunks = [
        chunk
        async for chunk in service.stream(
            "sum-two",
            "EDITOR-CODE",
            "Debrief my submission.",
            mode="debrief",
            attempt_id=outcome.attempt_id,
        )
    ]
    assert "".join(
        str(chunk["text"]) for chunk in chunks if chunk["type"] == "delta"
    ) == "ok"
    assert "SUBMITTED-CODE" in provider.system
    assert "EDITOR-CODE" not in provider.system
    assert "debrief" in provider.system.lower()
    assert "Recent attempts" in provider.system

    bad = [
        chunk
        async for chunk in service.stream(
            "sum-two", "code", "Debrief.", mode="debrief", attempt_id=9999
        )
    ]
    assert bad == [
        {"type": "error", "message": "attempt 9999 not found for this question"}
    ]
    await engine.dispose()
