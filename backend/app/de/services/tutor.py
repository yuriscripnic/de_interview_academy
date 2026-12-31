"""Tutor context assembly and streaming service."""

from __future__ import annotations

from collections.abc import AsyncIterator
from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import select

from app.de.content.registry import ContentRegistry
from app.de.models import Attempt, TutorMessage
from app.de.services.progress import ProgressService
from app.de.services.tutor_prompts import render_system_prompt
from app.shared.services.tutor_providers import TutorProvider


@dataclass
class TutorContext:
    system: str
    messages: list[dict[str, str]]


class TutorService:
    def __init__(
        self,
        content: ContentRegistry,
        progress: ProgressService,
        provider: TutorProvider,
        max_context_tokens: int = 6000,
    ) -> None:
        self.content = content
        self.progress = progress
        self.session_factory = progress.session_factory
        self.provider = provider
        self.max_context_tokens = max_context_tokens

    async def _recent_attempts(self, slug: str, limit: int = 5) -> list[dict]:
        async with self.session_factory() as session:
            rows = (
                await session.execute(
                    select(Attempt)
                    .where(Attempt.question_slug == slug)
                    .order_by(Attempt.id.desc())
                    .limit(limit)
                )
            ).scalars().all()
        return [
            {
                "mode": row.mode,
                "status": row.status,
                "passed": row.passed,
                "total": row.total,
            }
            for row in rows
        ]

    async def _attempt_for_debrief(self, slug: str, attempt_id: int | None) -> Attempt | None:
        async with self.session_factory() as session:
            query = select(Attempt).where(Attempt.question_slug == slug)
            if attempt_id is not None:
                query = query.where(Attempt.id == attempt_id)
            attempt = (
                await session.execute(
                    query.order_by(Attempt.id.desc()).limit(1)
                )
            ).scalar_one_or_none()
        if attempt is None and attempt_id is not None:
            raise ValueError(
                f"attempt {attempt_id} not found for this question"
            )
        return attempt

    async def _history(self, slug: str) -> list[dict[str, str]]:
        async with self.session_factory() as session:
            rows = (
                await session.execute(
                    select(TutorMessage)
                    .where(TutorMessage.question_slug == slug)
                    .order_by(TutorMessage.id.desc())
                    .limit(12)
                )
            ).scalars().all()
        return [
            {"role": row.role, "content": row.content} for row in reversed(rows)
        ]

    async def build_context(
        self,
        slug: str,
        code: str = "",
        mode: str = "chat",
        attempt_id: int | None = None,
    ) -> TutorContext:
        question = self.content.question(slug)
        meta = question.meta
        track = self.content.track(meta.track)
        topic_title = next(
            (topic.title for topic in track.topics if topic.slug == meta.topic),
            meta.topic,
        )
        info = await self.progress.progress_for(slug)
        max_level = info.max_hint_level
        revealed_hints = [
            hint for hint in question.hints if hint.level <= max_level
        ]
        approach = None
        if question.approach and (
            info.last_pass_at is not None or max_level >= 5
        ):
            approach = question.approach
        concept_answer = None
        if meta.type == "conceptual":
            review = await self.progress.concept_progress(slug)
            if review is not None and review.last_revealed_at is not None:
                concept_answer = question.answer
        recent = await self._recent_attempts(slug)
        last_attempt: dict | None = None
        if mode == "debrief":
            attempt = await self._attempt_for_debrief(slug, attempt_id)
            if attempt is not None:
                last_attempt = {
                    "status": attempt.status,
                    "passed": attempt.passed,
                    "total": attempt.total,
                }
                code = attempt.code
        if last_attempt is None and recent:
            last_attempt = recent[0]
        history = await self._history(slug)
        system = render_system_prompt(
            question=question,
            track_title=track.title,
            topic_title=topic_title,
            revealed_hints=revealed_hints,
            max_hint_level=max_level,
            code=code,
            last_attempt=last_attempt,
            recent_attempts=recent,
            approach=approach,
            concept_answer=concept_answer,
            debrief=(mode == "debrief"),
        )
        system = system[: self.max_context_tokens * 4]
        return TutorContext(system=system, messages=history)

    async def stream(
        self,
        slug: str,
        code: str,
        message: str,
        mode: str = "chat",
        attempt_id: int | None = None,
    ) -> AsyncIterator[dict[str, object]]:
        try:
            context = await self.build_context(
                slug, code=code, mode=mode, attempt_id=attempt_id
            )
            async with self.session_factory() as session:
                session.add(
                    TutorMessage(
                        question_slug=slug,
                        role="user",
                        content=message,
                        created_at=datetime.now(UTC),
                    )
                )
                await session.commit()
            context.messages = [
                *context.messages,
                {"role": "user", "content": message},
            ]
            parts: list[str] = []
            async for chunk in self.provider.stream(
                context.system, context.messages
            ):
                parts.append(chunk)
                yield {"type": "delta", "text": chunk}
            async with self.session_factory() as session:
                session.add(
                    TutorMessage(
                        question_slug=slug,
                        role="assistant",
                        content="".join(parts),
                        created_at=datetime.now(UTC),
                    )
                )
                await session.commit()
            yield {"type": "done"}
        except Exception as exc:  # noqa: BLE001 - surface a safe SSE error
            yield {"type": "error", "message": str(exc)}

    async def messages(self, slug: str) -> list[TutorMessage]:
        self.content.question(slug)
        async with self.session_factory() as session:
            rows = (
                await session.execute(
                    select(TutorMessage)
                    .where(TutorMessage.question_slug == slug)
                    .order_by(TutorMessage.id)
                )
            ).scalars().all()
            return list(rows)

    async def clear(self, slug: str) -> None:
        self.content.question(slug)
        async with self.session_factory() as session:
            rows = (
                await session.execute(
                    select(TutorMessage).where(TutorMessage.question_slug == slug)
                )
            ).scalars().all()
            for row in rows:
                await session.delete(row)
            await session.commit()
