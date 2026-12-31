import random
from dataclasses import asdict
from datetime import UTC
from pathlib import Path

import pytest
from content_fixtures import write_fixture_content

from app.de.content.registry import ContentRegistry, load_content
from app.de.models import DeBase
from app.de.services.interview import (
    InterviewClosedError,
    InterviewService,
    parse_verdict,
)
from app.de.services.progress import ProgressService
from app.shared.db.session import create_engine, init_db, session_factory
from app.shared.services.runner import CaseResult, RunResult
from app.shared.services.tutor_providers import DisabledProvider


class FakeProvider:
    def __init__(self, report_text: str = "Verdict: Solid\n\n## What went well\nClear."):
        self.report_text = report_text

    async def stream(self, system, messages):
        if "interview report" in system.lower():
            yield self.report_text
        else:
            yield "What is your approach?"


class FailingProvider:
    async def stream(self, system, messages):
        raise RuntimeError("provider down")
        yield ""


async def make_service(tmp_path: Path, provider=None):
    content_dir = tmp_path / "content"
    write_fixture_content(content_dir)
    content = ContentRegistry(load_content(content_dir))
    db_path = tmp_path / "db.sqlite"
    engine = create_engine(db_path)
    await init_db(db_path, engine=engine, base=DeBase)
    progress = ProgressService(content, session_factory(db_path, engine=engine), UTC)
    service = InterviewService(
        content, progress, provider or DisabledProvider(), UTC,
        rng=random.Random(0),
    )
    return service, progress, engine


async def test_start_selects_matching_track_and_difficulty_and_hides_answers(tmp_path):
    service, _progress, engine = await make_service(tmp_path)
    started = await service.start(track="python", difficulty="beginner")
    assert started.question.slug == "sum-two"
    assert started.track == "python"
    assert started.difficulty == "beginner"
    assert started.time_limit_s == 2700
    assert started.status == "active"
    payload = asdict(started.question)
    assert set(payload) == {
        "slug", "title", "statement", "engine", "starter_code", "difficulty"
    }
    text = str(payload)
    assert "hint 1" not in text
    assert "return a + b" not in text
    assert "Use the + operator." not in text

    sql_started = await service.start(track="sql", difficulty="any", time_limit_s=600)
    assert sql_started.question.slug == "sql-count"
    assert sql_started.track == "sql"
    assert sql_started.time_limit_s == 600

    with pytest.raises(ValueError):
        await service.start(track="python", difficulty="advanced")

    any_started = await service.start(track="any", difficulty="any")
    assert any_started.question.slug in {"sum-two", "sql-count"}

    history = await service.history(started.session_id)
    assert history.session_id == started.session_id
    assert [message.role for message in history.messages] == ["assistant"]
    await engine.dispose()


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Verdict: Strong\n\n## What", "strong"),
        ("## Verdict: Needs work", "needs_work"),
        ("Verdict: Solid", "solid"),
        ("Verdict: Strong\nVerdict: Solid", "strong"),
        ("no verdict here", "needs_work"),
    ],
)
def test_parse_verdict(text, expected):
    assert parse_verdict(text) == expected


async def test_finish_parses_first_verdict_line(tmp_path):
    provider = FakeProvider("Verdict: Strong\n\nVerdict: Solid\nDetails.")
    service, _progress, engine = await make_service(tmp_path, provider)
    started = await service.start(track="python", difficulty="beginner")
    result = await service.finish(started.session_id)
    assert result.status == "finished"
    assert result.verdict == "strong"
    assert result.report.startswith("Verdict: Strong")
    history = await service.history(started.session_id)
    assert history.status == "finished"
    assert history.verdict == "strong"
    assert history.report == result.report
    replay = await service.finish(started.session_id)
    assert replay.report == result.report
    await engine.dispose()


async def test_finish_without_provider_falls_back_to_run_facts(tmp_path):
    service, progress, engine = await make_service(tmp_path)
    started = await service.start(track="python", difficulty="beginner")
    question = service.content.question(started.question.slug)
    passed = RunResult(
        status="passed",
        cases=[CaseResult(name="v", visible=True, passed=True, duration_ms=1)],
        duration_ms=1,
        stdout="",
        stderr="",
    )
    await progress.record_submission(question, "def add(a, b):\n    return a + b\n", "submit", passed)
    result = await service.finish(started.session_id, "def add(a, b):\n    return a + b\n")
    assert result.status == "finished"
    assert result.verdict == "solid"
    assert "Verdict: Solid" in result.report
    assert "not configured" in result.report
    await engine.dispose()


async def test_finish_with_failing_provider_falls_back(tmp_path):
    provider = FailingProvider()
    service, _progress, engine = await make_service(tmp_path, provider)
    started = await service.start(track="python", difficulty="beginner")
    result = await service.finish(started.session_id)
    assert result.status == "finished"
    assert "Verdict:" in result.report
    assert "not configured" in result.report
    await engine.dispose()


async def test_chat_persists_both_messages_and_requires_provider(tmp_path):
    provider = FakeProvider()
    service, _progress, engine = await make_service(tmp_path, provider)
    started = await service.start(track="python", difficulty="beginner")
    chunks = [
        chunk
        async for chunk in service.stream(
            started.session_id, "My approach is a hash map.", "code"
        )
    ]
    assert "".join(
        str(chunk["text"]) for chunk in chunks if chunk["type"] == "delta"
    ) == "What is your approach?"
    history = await service.history(started.session_id)
    assert [message.role for message in history.messages] == [
        "assistant", "user", "assistant"
    ]
    await engine.dispose()

    service2, _progress2, engine2 = await make_service(tmp_path / "two")
    started2 = await service2.start(track="python", difficulty="beginner")
    chunks = [
        chunk async for chunk in service2.stream(started2.session_id, "hi", "code")
    ]
    assert chunks == [
        {"type": "error", "message": "interviewer is not configured"}
    ]
    history2 = await service2.history(started2.session_id)
    assert [message.role for message in history2.messages] == ["assistant"]
    await engine2.dispose()


async def test_chat_after_finish_raises_closed(tmp_path):
    service, _progress, engine = await make_service(tmp_path)
    started = await service.start(track="python", difficulty="beginner")
    await service.finish(started.session_id)
    with pytest.raises(InterviewClosedError):
        [
            chunk
            async for chunk in service.stream(started.session_id, "again", "code")
        ]
    await engine.dispose()


async def test_in_session_attempts_exclude_older_and_include_new(tmp_path):
    service, progress, engine = await make_service(tmp_path)
    started = await service.start(track="python", difficulty="beginner")
    question = service.content.question(started.question.slug)
    result = RunResult(
        status="passed",
        cases=[CaseResult(name="v", visible=True, passed=True, duration_ms=1)],
        duration_ms=1,
        stdout="",
        stderr="",
    )
    await progress.record_submission(question, "code", "submit", result)
    history = await service.history(started.session_id)
    row = await service.get_session(started.session_id)
    attempts = await service.in_session_attempts(row)
    assert len(attempts) == 1
    assert attempts[0]["passed"] == 1
    assert attempts[0]["status"] == "passed"
    assert history.status == "active"
    await engine.dispose()
