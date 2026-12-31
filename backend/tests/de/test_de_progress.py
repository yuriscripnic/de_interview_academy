from datetime import UTC

import pytest
from sqlalchemy import func, select

from app.de.content.registry import ContentRegistry
from app.de.content.schema import (
    ContentBundle,
    Hint,
    Question,
    QuestionMeta,
    TopicSpec,
    TrackContent,
)
from app.de.models import Attempt, DeBase, Mistake
from app.de.services.progress import HintOrderError, ProgressService
from app.shared.db.session import create_engine, init_db, session_factory
from app.shared.services.runner import CaseResult, RunResult


def build_content(*, with_concept: bool = True) -> ContentRegistry:
    track = TrackContent(
        slug="python",
        title="Python",
        description="Python track",
        topics=[TopicSpec(slug="basics", title="Basics", description="Basics")],
        order=1,
    )
    coding = Question(
        meta=QuestionMeta(
            slug="sum-two",
            title="Sum Two",
            track="python",
            topic="basics",
            type="coding",
            difficulty="beginner",
            estimated_minutes=5,
            engine="python",
            function_name="add",
        ),
        statement="Add two numbers.",
        hints=[Hint(level=level, text=f"hint {level}") for level in range(1, 5)],
        starter_code="def add(a, b): ...",
        reference_code="def add(a, b):\n    return a + b\n",
        cases=[],
    )
    questions = {"sum-two": coding}
    if with_concept:
        concept = Question(
            meta=QuestionMeta(
                slug="idempotency",
                title="Idempotency",
                track="python",
                topic="basics",
                type="conceptual",
                difficulty="intermediate",
                estimated_minutes=4,
            ),
            statement="Explain idempotency.",
            answer="Use idempotent writes.",
        )
        questions["idempotency"] = concept
    return ContentRegistry(
        ContentBundle(tracks={"python": track}, questions=questions, quizzes={})
    )


@pytest.fixture
async def service(tmp_path):
    db_path = tmp_path / "db.sqlite"
    engine = create_engine(db_path)
    await init_db(db_path, engine=engine, base=DeBase)
    factory = session_factory(db_path, engine=engine)
    yield ProgressService(build_content(), factory, UTC), factory
    await engine.dispose()


def passed_result() -> RunResult:
    return RunResult(
        status="passed",
        cases=[CaseResult(name="v", visible=True, passed=True, duration_ms=1)],
        duration_ms=1,
        stdout="",
        stderr="",
    )


def failed_result(visible: bool = True) -> RunResult:
    return RunResult(
        status="failed",
        cases=[CaseResult(name="v", visible=visible, passed=False, duration_ms=1)],
        duration_ms=1,
        stdout="",
        stderr="",
    )


async def test_first_pass_awards_xp_and_later_passes_do_not(service):
    progress, _factory = service
    question = progress.content.question("sum-two")
    first = await progress.record_submission(question, "code", "submit", passed_result())
    assert first.xp_awarded == 100
    second = await progress.record_submission(question, "code", "submit", passed_result())
    assert second.xp_awarded == 0
    profile = await progress.profile()
    assert profile.total_xp == 100
    info = await progress.progress_for("sum-two")
    assert info.solve_count == 2
    assert info.first_solved_at is not None


async def test_hint_multiplier_uses_highest_hint_since_previous_pass(service):
    progress, _factory = service
    await progress.reveal_hint("sum-two", 1)
    await progress.reveal_hint("sum-two", 2)
    question = progress.content.question("sum-two")
    outcome = await progress.record_submission(question, "code", "submit", passed_result())
    assert outcome.xp_awarded == 60
    info = await progress.progress_for("sum-two")
    assert info.best_solve_hint_level == 2
    await progress.reveal_hint("sum-two", 3)
    await progress.reveal_hint("sum-two", 4)
    later = await progress.record_submission(question, "code", "submit", passed_result())
    assert later.xp_awarded == 0
    info = await progress.progress_for("sum-two")
    assert info.best_solve_hint_level == 2


async def test_independent_resolve_upgrades_mastery_without_extra_xp(service):
    progress, _factory = service
    await progress.reveal_hint("sum-two", 1)
    question = progress.content.question("sum-two")
    first = await progress.record_submission(question, "code", "submit", passed_result())
    assert first.xp_awarded == 80
    info = await progress.progress_for("sum-two")
    assert info.mastery_state == "solved_with_hints"
    second = await progress.record_submission(question, "code", "submit", passed_result())
    assert second.xp_awarded == 0
    info = await progress.progress_for("sum-two")
    assert info.mastery_state == "mastered"
    assert info.best_solve_hint_level == 0
    profile = await progress.profile()
    assert profile.total_xp == 80
    assert profile.mastered_count == 1


async def test_run_records_attempt_and_streak_day_without_xp(service):
    progress, factory = service
    question = progress.content.question("sum-two")
    outcome = await progress.record_submission(question, "code", "run", passed_result())
    assert outcome.xp_awarded == 0
    profile = await progress.profile()
    assert profile.total_xp == 0
    assert profile.current_streak == 1
    assert profile.solved_count == 0
    info = await progress.progress_for("sum-two")
    assert info.best_solve_hint_level is None
    assert info.first_solved_at is None
    async with factory() as session:
        attempts = (await session.execute(select(func.count()).select_from(Attempt))).scalar_one()
    assert attempts == 1


async def test_concept_reveal_and_rate_have_no_xp_or_attempts(service):
    progress, factory = service
    with pytest.raises(ValueError):
        await progress.rate_concept("idempotency", "got-it")
    answer = await progress.reveal_concept("idempotency")
    assert answer == "Use idempotent writes."
    await progress.reveal_concept("idempotency")
    info = await progress.concept_progress("idempotency")
    assert info is not None
    assert info.reveal_count == 2
    assert info.rating is None
    rated = await progress.rate_concept("idempotency", "got-it")
    assert rated.rating == "got-it"
    profile = await progress.profile()
    assert profile.total_xp == 0
    async with factory() as session:
        attempts = (await session.execute(select(func.count()).select_from(Attempt))).scalar_one()
    assert attempts == 0


async def test_concept_reveal_counts_toward_streak(service):
    progress, _factory = service
    await progress.reveal_concept("idempotency")
    profile = await progress.profile()
    assert profile.current_streak == 1
    assert profile.total_xp == 0


async def test_hint_order_and_level_validation(service):
    progress, _factory = service
    with pytest.raises(HintOrderError):
        await progress.reveal_hint("sum-two", 2)
    with pytest.raises(ValueError):
        await progress.reveal_hint("sum-two", 6)
    with pytest.raises(ValueError):
        await progress.reveal_hint("idempotency", 1)
    await progress.reveal_hint("sum-two", 1)
    await progress.reveal_hint("sum-two", 2)
    await progress.reveal_hint("sum-two", 3)
    await progress.reveal_hint("sum-two", 4)
    reference = await progress.reveal_hint("sum-two", 5)
    assert "return a + b" in reference


async def test_manual_mistake_upserts_by_attempt_id(service):
    progress, factory = service
    question = progress.content.question("sum-two")
    outcome = await progress.record_submission(question, "code", "run", failed_result())
    first = await progress.add_manual_mistake("sum-two", outcome.attempt_id, "boundary", "note")
    assert first.source == "manual"
    assert first.type == "boundary"
    second = await progress.add_manual_mistake("sum-two", outcome.attempt_id, "implementation", "updated")
    assert second.id == first.id
    assert second.type == "implementation"
    assert second.note == "updated"
    async with factory() as session:
        rows = (await session.execute(select(Mistake))).scalars().all()
    assert len(rows) == 1


async def test_dashboard_groups_by_track_and_reports_continue_question(service):
    progress, _factory = service
    empty = await progress.dashboard()
    assert empty.profile.total_xp == 0
    assert empty.continue_question is None
    assert [track.slug for track in empty.tracks] == ["python"]
    assert empty.tracks[0].total_questions == 2
    assert empty.tracks[0].topics[0].question_count == 2
    assert empty.concept_reviews.total == 0

    question = progress.content.question("sum-two")
    await progress.record_submission(question, "code", "run", failed_result())
    dashboard = await progress.dashboard()
    assert dashboard.continue_question is not None
    assert dashboard.continue_question.slug == "sum-two"
    assert dashboard.continue_question.type == "coding"
    assert len(dashboard.recent_activity) == 1
    assert dashboard.recent_activity[0].question_title == "Sum Two"
    assert dashboard.tracks[0].in_progress == 1

    await progress.reveal_concept("idempotency")
    await progress.rate_concept("idempotency", "needs-review")
    dashboard = await progress.dashboard()
    assert dashboard.concept_reviews.total == 1
    assert dashboard.concept_reviews.got_it == 0
    assert dashboard.concept_reviews.needs_review == 1


async def test_unknown_question_raises_key_error(service):
    progress, _factory = service
    with pytest.raises(KeyError):
        await progress.progress_for("nope")
    with pytest.raises(KeyError):
        await progress.reveal_hint("nope", 1)
    with pytest.raises(KeyError):
        await progress.reveal_concept("nope")
    with pytest.raises(KeyError):
        await progress.rate_concept("nope", "got-it")
    with pytest.raises(KeyError):
        await progress.concept_progress("nope")
    with pytest.raises(KeyError):
        await progress.add_manual_mistake("nope", 1, "boundary", None)
