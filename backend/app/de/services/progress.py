"""Progress, XP, mastery, streaks, concept reviews, and dashboard aggregation."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, tzinfo
from typing import Literal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.de.content.registry import ContentRegistry
from app.de.content.schema import Question
from app.de.models import (
    Attempt,
    CodeDraft,
    ConceptReview,
    HintReveal,
    Mistake,
    QuestionProgress,
    XpEvent,
)
from app.shared.core.mastery import attributed_hint_level, mastery_state
from app.shared.core.streaks import active_dates, current_streak, longest_streak
from app.shared.core.xp import level_info, xp_for_hint_level
from app.shared.services.runner import RunResult

MISTAKE_TYPES = (
    "pattern-recognition",
    "algorithm-choice",
    "implementation",
    "boundary",
    "complexity",
    "efficiency",
    "python-api",
    "explanation",
    "time-management",
)


class HintOrderError(Exception):
    """Raised when a hint is requested out of order."""


@dataclass
class ProfileInfo:
    total_xp: int
    level: int
    xp_into_level: int
    xp_for_next: int
    current_streak: int
    longest_streak: int
    solved_count: int
    mastered_count: int


@dataclass
class ProgressInfo:
    question_slug: str
    mastery_state: str
    best_solve_hint_level: int | None
    max_hint_level: int
    solve_count: int
    first_solved_at: datetime | None
    last_pass_at: datetime | None
    last_code: str | None


@dataclass
class SubmissionOutcome:
    attempt_id: int
    xp_awarded: int
    mistake_type: str | None
    profile: ProfileInfo


@dataclass
class ConceptReviewInfo:
    question_slug: str
    reveal_count: int
    first_revealed_at: datetime | None
    last_revealed_at: datetime | None
    rating: str | None


@dataclass
class MistakeInfo:
    id: int
    question_slug: str
    attempt_id: int | None
    type: str
    source: str
    note: str | None


@dataclass
class TopicCount:
    slug: str
    title: str
    description: str
    question_count: int


@dataclass
class TrackSummary:
    slug: str
    title: str
    description: str
    order: int
    topics: list[TopicCount]
    total_questions: int
    mastered: int
    solved_with_hints: int
    in_progress: int


@dataclass
class RecentActivity:
    id: int
    question_slug: str
    question_title: str
    mode: str
    status: str
    passed: int
    total: int
    created_at: datetime


@dataclass
class ContinueQuestion:
    slug: str
    title: str
    track: str
    type: str
    last_attempt_at: datetime


@dataclass
class ConceptCounts:
    total: int
    got_it: int
    needs_review: int


@dataclass
class DashboardInfo:
    profile: ProfileInfo
    tracks: list[TrackSummary]
    continue_question: ContinueQuestion | None
    recent_activity: list[RecentActivity]
    concept_reviews: ConceptCounts


def _aware(value: datetime) -> datetime:
    return value if value.tzinfo is not None else value.replace(tzinfo=UTC)


def classify_mistake(result: RunResult) -> str | None:
    if result.status == "timeout":
        return "efficiency"
    if result.status == "error":
        return "implementation"
    if result.status == "failed":
        if any(case.visible and not case.passed for case in result.cases):
            return "implementation"
        if any(not case.visible and not case.passed for case in result.cases):
            return "boundary"
    return None


class ProgressService:
    def __init__(
        self,
        content: ContentRegistry,
        session_factory: async_sessionmaker[AsyncSession],
        tz: tzinfo,
    ) -> None:
        self.content = content
        self.session_factory = session_factory
        self.timezone = tz

    async def _get_or_create(
        self, session: AsyncSession, slug: str
    ) -> QuestionProgress:
        progress = await session.get(QuestionProgress, slug)
        if progress is None:
            progress = QuestionProgress(
                question_slug=slug, max_hint_level=0, mastery_state="in_progress"
            )
            session.add(progress)
            await session.flush()
        return progress

    @staticmethod
    def _hint_text(question: Question, level: int) -> str:
        if level == 5:
            return question.reference_code or ""
        return next(hint.text for hint in question.hints if hint.level == level)

    async def reveal_hint(self, slug: str, level: int) -> str:
        question = self.content.question(slug)
        if question.meta.type != "coding":
            raise ValueError("hints are only available for coding questions")
        if level < 1 or level > 5:
            raise ValueError("hint level must be between 1 and 5")
        async with self.session_factory() as session:
            progress = await self._get_or_create(session, slug)
            if level <= progress.max_hint_level:
                return self._hint_text(question, level)
            if level != progress.max_hint_level + 1:
                raise HintOrderError(
                    f"hint {level} cannot be revealed before hint "
                    f"{progress.max_hint_level + 1}"
                )
            now = datetime.now(UTC)
            session.add(HintReveal(question_slug=slug, level=level, created_at=now))
            progress.max_hint_level = level
            progress.first_seen_at = progress.first_seen_at or now
            await session.commit()
        return self._hint_text(question, level)

    async def record_submission(
        self, question: Question, code: str, mode: str, result: RunResult
    ) -> SubmissionOutcome:
        now = datetime.now(UTC)
        slug = question.meta.slug
        xp_awarded = 0
        mistake_type = classify_mistake(result)
        async with self.session_factory() as session:
            progress = await self._get_or_create(session, slug)
            hint_rows = [
                (_aware(created_at), level)
                for created_at, level in (
                    await session.execute(
                        select(HintReveal.created_at, HintReveal.level)
                        .where(HintReveal.question_slug == slug)
                        .order_by(HintReveal.created_at)
                    )
                ).all()
            ]
            last_pass = progress.last_pass_at
            attributed = attributed_hint_level(
                hint_rows, _aware(last_pass) if last_pass is not None else None
            )
            attempt = Attempt(
                question_slug=slug,
                mode=mode,
                code=code,
                passed=sum(1 for case in result.cases if case.passed),
                total=len(result.cases),
                status=result.status,
                max_hint_level_at_submit=attributed,
                duration_ms=result.duration_ms,
                created_at=now,
            )
            session.add(attempt)
            await session.flush()
            progress.first_seen_at = progress.first_seen_at or now
            progress.last_attempt_at = now

            if mode == "submit" and result.status == "passed":
                first_pass = progress.first_solved_at is None
                if first_pass:
                    xp_awarded = xp_for_hint_level(attributed)
                    if xp_awarded:
                        session.add(
                            XpEvent(
                                kind="solve",
                                question_slug=slug,
                                amount=xp_awarded,
                                created_at=now,
                            )
                        )
                progress.first_solved_at = progress.first_solved_at or now
                progress.last_pass_at = now
                progress.solve_count = (progress.solve_count or 0) + 1
                if attributed == 0:
                    progress.independent_solve_count = (
                        progress.independent_solve_count or 0
                    ) + 1
                if progress.best_solve_hint_level is None:
                    progress.best_solve_hint_level = attributed
                else:
                    progress.best_solve_hint_level = min(
                        progress.best_solve_hint_level, attributed
                    )
                progress.mastery_state = mastery_state(
                    progress.best_solve_hint_level, True
                )

            if mistake_type:
                session.add(
                    Mistake(
                        question_slug=slug,
                        attempt_id=attempt.id,
                        type=mistake_type,
                        source="auto",
                        created_at=now,
                    )
                )
            draft = await session.get(CodeDraft, slug)
            if draft is not None:
                await session.delete(draft)
            await session.commit()
            attempt_id = attempt.id
        profile = await self.profile()
        return SubmissionOutcome(
            attempt_id=attempt_id,
            xp_awarded=xp_awarded,
            mistake_type=mistake_type,
            profile=profile,
        )

    async def progress_for(self, slug: str) -> ProgressInfo:
        self.content.question(slug)
        async with self.session_factory() as session:
            progress = await session.get(QuestionProgress, slug)
            last_attempt = (
                await session.execute(
                    select(Attempt)
                    .where(Attempt.question_slug == slug)
                    .order_by(Attempt.created_at.desc(), Attempt.id.desc())
                    .limit(1)
                )
            ).scalar_one_or_none()
            last_code = last_attempt.code if last_attempt else None
            if progress is None:
                return ProgressInfo(
                    question_slug=slug,
                    mastery_state="unseen",
                    best_solve_hint_level=None,
                    max_hint_level=0,
                    solve_count=0,
                    first_solved_at=None,
                    last_pass_at=None,
                    last_code=last_code,
                )
            return ProgressInfo(
                question_slug=slug,
                mastery_state=progress.mastery_state,
                best_solve_hint_level=progress.best_solve_hint_level,
                max_hint_level=progress.max_hint_level,
                solve_count=progress.solve_count,
                first_solved_at=(
                    _aware(progress.first_solved_at)
                    if progress.first_solved_at
                    else None
                ),
                last_pass_at=(
                    _aware(progress.last_pass_at) if progress.last_pass_at else None
                ),
                last_code=last_code,
            )

    async def save_code_draft(self, slug: str, code: str) -> None:
        self.content.question(slug)
        async with self.session_factory() as session:
            draft = await session.get(CodeDraft, slug)
            now = datetime.now(UTC)
            if draft is None:
                session.add(CodeDraft(question_slug=slug, code=code, updated_at=now))
            else:
                draft.code = code
                draft.updated_at = now
            await session.commit()

    async def code_draft(self, slug: str) -> str | None:
        self.content.question(slug)
        async with self.session_factory() as session:
            draft = await session.get(CodeDraft, slug)
            return draft.code if draft is not None else None

    async def add_manual_mistake(
        self, slug: str, attempt_id: int, mistake_type: str, note: str | None
    ) -> MistakeInfo:
        self.content.question(slug)
        if mistake_type not in MISTAKE_TYPES:
            raise ValueError(f"unknown mistake type: {mistake_type}")
        async with self.session_factory() as session:
            mistake = (
                await session.execute(
                    select(Mistake).where(Mistake.attempt_id == attempt_id)
                )
            ).scalar_one_or_none()
            if mistake is None:
                mistake = Mistake(
                    question_slug=slug,
                    attempt_id=attempt_id,
                    type=mistake_type,
                    source="manual",
                    note=note,
                    created_at=datetime.now(UTC),
                )
                session.add(mistake)
            else:
                mistake.type = mistake_type
                mistake.source = "manual"
                if note is not None:
                    mistake.note = note
            await session.commit()
            return MistakeInfo(
                id=mistake.id,
                question_slug=mistake.question_slug,
                attempt_id=mistake.attempt_id,
                type=mistake.type,
                source=mistake.source,
                note=mistake.note,
            )

    @staticmethod
    def _concept_info(review: ConceptReview) -> ConceptReviewInfo:
        return ConceptReviewInfo(
            question_slug=review.question_slug,
            reveal_count=review.reveal_count,
            first_revealed_at=(
                _aware(review.first_revealed_at) if review.first_revealed_at else None
            ),
            last_revealed_at=(
                _aware(review.last_revealed_at) if review.last_revealed_at else None
            ),
            rating=review.rating,
        )

    async def reveal_concept(self, slug: str) -> str:
        question = self.content.question(slug)
        if question.meta.type != "conceptual":
            raise ValueError("question is not conceptual")
        if not question.answer:
            raise ValueError("conceptual question has no answer")
        now = datetime.now(UTC)
        async with self.session_factory() as session:
            review = (
                await session.execute(
                    select(ConceptReview).where(ConceptReview.question_slug == slug)
                )
            ).scalar_one_or_none()
            if review is None:
                review = ConceptReview(
                    question_slug=slug,
                    reveal_count=1,
                    first_revealed_at=now,
                    last_revealed_at=now,
                    rating=None,
                    updated_at=now,
                )
                session.add(review)
            else:
                review.reveal_count = (review.reveal_count or 0) + 1
                review.last_revealed_at = now
                review.updated_at = now
            await session.commit()
        return question.answer

    async def rate_concept(
        self, slug: str, rating: Literal["got-it", "needs-review"]
    ) -> ConceptReviewInfo:
        question = self.content.question(slug)
        if question.meta.type != "conceptual":
            raise ValueError("question is not conceptual")
        if rating not in ("got-it", "needs-review"):
            raise ValueError(f"unknown rating: {rating}")
        async with self.session_factory() as session:
            review = (
                await session.execute(
                    select(ConceptReview).where(ConceptReview.question_slug == slug)
                )
            ).scalar_one_or_none()
            if review is None or review.first_revealed_at is None:
                raise ValueError("concept answer has not been revealed yet")
            review.rating = rating
            review.updated_at = datetime.now(UTC)
            await session.commit()
            return self._concept_info(review)

    async def concept_progress(self, slug: str) -> ConceptReviewInfo | None:
        self.content.question(slug)
        async with self.session_factory() as session:
            review = (
                await session.execute(
                    select(ConceptReview).where(ConceptReview.question_slug == slug)
                )
            ).scalar_one_or_none()
            if review is None:
                return None
            return self._concept_info(review)

    async def profile(self) -> ProfileInfo:
        async with self.session_factory() as session:
            total_xp = int(
                (
                    await session.execute(
                        select(func.coalesce(func.sum(XpEvent.amount), 0))
                    )
                ).scalar_one()
            )
            info = level_info(total_xp)
            attempt_times = (
                await session.execute(select(Attempt.created_at))
            ).scalars().all()
            concept_times = (
                await session.execute(
                    select(ConceptReview.last_revealed_at).where(
                        ConceptReview.last_revealed_at.is_not(None)
                    )
                )
            ).scalars().all()
            moments = [
                *attempt_times,
                *(moment for moment in concept_times if moment is not None),
            ]
            dates = active_dates(
                (_aware(moment) for moment in moments),
                self.timezone,
            )
            today = datetime.now(self.timezone).date()
            solved_count = int(
                (
                    await session.execute(
                        select(func.count())
                        .select_from(QuestionProgress)
                        .where(QuestionProgress.first_solved_at.is_not(None))
                    )
                ).scalar_one()
            )
            mastered_count = int(
                (
                    await session.execute(
                        select(func.count())
                        .select_from(QuestionProgress)
                        .where(QuestionProgress.mastery_state == "mastered")
                    )
                ).scalar_one()
            )
        return ProfileInfo(
            total_xp=total_xp,
            level=info.level,
            xp_into_level=info.xp_into_level,
            xp_for_next=info.xp_for_next,
            current_streak=current_streak(dates, today),
            longest_streak=longest_streak(dates),
            solved_count=solved_count,
            mastered_count=mastered_count,
        )

    def _question_title(self, slug: str) -> str:
        try:
            return self.content.question(slug).meta.title
        except KeyError:
            return slug

    async def _track_summaries(self, session: AsyncSession) -> list[TrackSummary]:
        rows = (await session.execute(select(QuestionProgress))).scalars().all()
        by_slug = {row.question_slug: row for row in rows}
        summaries: list[TrackSummary] = []
        for track in self.content.tracks():
            questions = self.content.questions_for_track(track.slug)
            states = [by_slug.get(question.meta.slug) for question in questions]
            mastered = sum(
                1 for state in states if state and state.mastery_state == "mastered"
            )
            hinted = sum(
                1
                for state in states
                if state and state.mastery_state == "solved_with_hints"
            )
            in_progress = sum(
                1
                for state in states
                if state and state.mastery_state == "in_progress"
            )
            topics = [
                TopicCount(
                    slug=topic.slug,
                    title=topic.title,
                    description=topic.description,
                    question_count=sum(
                        1 for question in questions if question.meta.topic == topic.slug
                    ),
                )
                for topic in track.topics
            ]
            summaries.append(
                TrackSummary(
                    slug=track.slug,
                    title=track.title,
                    description=track.description,
                    order=track.order,
                    topics=topics,
                    total_questions=len(questions),
                    mastered=mastered,
                    solved_with_hints=hinted,
                    in_progress=in_progress,
                )
            )
        return summaries

    async def track_summaries(self) -> list[TrackSummary]:
        async with self.session_factory() as session:
            return await self._track_summaries(session)

    async def dashboard(self) -> DashboardInfo:
        profile = await self.profile()
        async with self.session_factory() as session:
            tracks = await self._track_summaries(session)
            recent_rows = (
                await session.execute(
                    select(Attempt)
                    .order_by(Attempt.created_at.desc(), Attempt.id.desc())
                    .limit(10)
                )
            ).scalars().all()
            recent = [
                RecentActivity(
                    id=attempt.id,
                    question_slug=attempt.question_slug,
                    question_title=self._question_title(attempt.question_slug),
                    mode=attempt.mode,
                    status=attempt.status,
                    passed=attempt.passed,
                    total=attempt.total,
                    created_at=_aware(attempt.created_at),
                )
                for attempt in recent_rows
            ]
            progress_rows = (
                await session.execute(select(QuestionProgress))
            ).scalars().all()
            states = {
                row.question_slug: row.mastery_state for row in progress_rows
            }
            reviews = (await session.execute(select(ConceptReview))).scalars().all()
            concept_counts = ConceptCounts(
                total=len(reviews),
                got_it=sum(1 for review in reviews if review.rating == "got-it"),
                needs_review=sum(
                    1 for review in reviews if review.rating == "needs-review"
                ),
            )
            latest: dict[str, datetime] = {}
            attempt_rows = (
                await session.execute(
                    select(Attempt.question_slug, Attempt.created_at)
                )
            ).all()
            for slug, created_at in attempt_rows:
                moment = _aware(created_at)
                if slug not in latest or moment > latest[slug]:
                    latest[slug] = moment
            for review in reviews:
                if review.last_revealed_at is None:
                    continue
                moment = _aware(review.last_revealed_at)
                if (
                    review.question_slug not in latest
                    or moment > latest[review.question_slug]
                ):
                    latest[review.question_slug] = moment

        continue_question: ContinueQuestion | None = None
        ordered = sorted(latest.items(), key=lambda item: item[1], reverse=True)
        chosen: tuple[str, datetime] | None = None
        for slug, moment in ordered:
            try:
                self.content.question(slug)
            except KeyError:
                continue
            if states.get(slug) != "mastered":
                chosen = (slug, moment)
                break
        if chosen is None:
            for slug, moment in ordered:
                try:
                    self.content.question(slug)
                except KeyError:
                    continue
                chosen = (slug, moment)
                break
        if chosen is not None:
            question = self.content.question(chosen[0])
            continue_question = ContinueQuestion(
                slug=question.meta.slug,
                title=question.meta.title,
                track=question.meta.track,
                type=question.meta.type,
                last_attempt_at=chosen[1],
            )
        return DashboardInfo(
            profile=profile,
            tracks=tracks,
            continue_question=continue_question,
            recent_activity=recent,
            concept_reviews=concept_counts,
        )

