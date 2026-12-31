"""Interview session orchestration."""

from __future__ import annotations

import random
import re
from collections.abc import AsyncIterator
from dataclasses import dataclass
from datetime import UTC, datetime, tzinfo
from typing import Any

from sqlalchemy import select

from app.de.content.registry import ContentRegistry
from app.de.content.schema import Question
from app.de.models import Attempt, InterviewMessage, InterviewSession
from app.de.services.progress import ProgressService
from app.shared.services.tutor_providers import DisabledProvider, TutorProvider

OPENING_MESSAGE = (
    "I'll be your interviewer today. Read the problem, then walk me through "
    "your approach before you code. Ask me any clarifying questions."
)


class InterviewClosedError(Exception):
    pass


def _aware(value: datetime) -> datetime:
    return value if value.tzinfo else value.replace(tzinfo=UTC)


@dataclass
class InterviewQuestion:
    slug: str
    title: str
    statement: str
    engine: str | None
    starter_code: str | None
    difficulty: str


@dataclass
class InterviewStart:
    session_id: int
    question: InterviewQuestion
    track: str
    difficulty: str
    time_limit_s: int
    started_at: datetime
    status: str


@dataclass
class InterviewMessageData:
    id: int
    role: str
    content: str
    created_at: datetime


@dataclass
class InterviewHistory:
    session_id: int
    question: InterviewQuestion
    track: str
    difficulty: str
    time_limit_s: int
    started_at: datetime
    finished_at: datetime | None
    status: str
    messages: list[InterviewMessageData]
    report: str | None
    verdict: str | None


@dataclass
class InterviewReport:
    report: str
    verdict: str
    status: str


class InterviewService:
    def __init__(
        self,
        content: ContentRegistry,
        progress: ProgressService,
        provider: TutorProvider,
        tz: tzinfo,
        max_context_tokens: int = 6000,
        rng: random.Random | None = None,
    ) -> None:
        self.content = content
        self.progress = progress
        self.session_factory = progress.session_factory
        self.provider = provider
        self.tz = tz
        self.max_context_tokens = max_context_tokens
        self.rng = rng or random.Random()

    def question_payload(self, question: Question) -> InterviewQuestion:
        return InterviewQuestion(
            slug=question.meta.slug,
            title=question.meta.title,
            statement=question.statement,
            engine=question.meta.engine,
            starter_code=question.starter_code,
            difficulty=question.meta.difficulty,
        )

    def _question_for_slug(self, slug: str) -> InterviewQuestion:
        try:
            return self.question_payload(self.content.question(slug))
        except KeyError:
            return InterviewQuestion(
                slug=slug,
                title=slug,
                statement="This question is no longer in the curriculum.",
                engine=None,
                starter_code=None,
                difficulty="unknown",
            )

    async def start(
        self,
        track: str = "any",
        difficulty: str = "any",
        time_limit_s: int = 2700,
    ) -> InterviewStart:
        pool = [
            question
            for question in self.content.questions()
            if question.meta.type == "coding"
            and (track == "any" or question.meta.track == track)
            and (difficulty == "any" or question.meta.difficulty == difficulty)
        ]
        if not pool:
            raise ValueError(
                "no coding question matches the requested track and difficulty"
            )
        async with self.session_factory() as session:
            previous = (
                await session.execute(
                    select(InterviewSession)
                    .order_by(InterviewSession.id.desc())
                    .limit(1)
                )
            ).scalar_one_or_none()
            if previous is not None and len(pool) > 1:
                filtered = [
                    question
                    for question in pool
                    if question.meta.slug != previous.question_slug
                ]
                if filtered:
                    pool = filtered
            question = self.rng.choice(pool)
            now = datetime.now(UTC)
            row = InterviewSession(
                question_slug=question.meta.slug,
                track=question.meta.track,
                difficulty=question.meta.difficulty,
                time_limit_s=time_limit_s,
                started_at=now,
                status="active",
            )
            session.add(row)
            await session.flush()
            session.add(
                InterviewMessage(
                    session_id=row.id,
                    role="assistant",
                    content=OPENING_MESSAGE,
                    created_at=now,
                )
            )
            await session.commit()
            session_id = row.id
        return InterviewStart(
            session_id=session_id,
            question=self.question_payload(question),
            track=question.meta.track,
            difficulty=question.meta.difficulty,
            time_limit_s=time_limit_s,
            started_at=now,
            status="active",
        )

    async def get_session(self, session_id: int) -> InterviewSession:
        async with self.session_factory() as session:
            row = await session.get(InterviewSession, session_id)
            if row is None:
                raise KeyError(session_id)
            return row

    async def history(self, session_id: int) -> InterviewHistory:
        async with self.session_factory() as session:
            row = await session.get(InterviewSession, session_id)
            if row is None:
                raise KeyError(session_id)
            messages = (
                await session.execute(
                    select(InterviewMessage)
                    .where(InterviewMessage.session_id == session_id)
                    .order_by(InterviewMessage.id)
                )
            ).scalars().all()
            return InterviewHistory(
                session_id=row.id,
                question=self._question_for_slug(row.question_slug),
                track=row.track,
                difficulty=row.difficulty,
                time_limit_s=row.time_limit_s,
                started_at=_aware(row.started_at),
                finished_at=(
                    _aware(row.finished_at) if row.finished_at else None
                ),
                status=row.status,
                messages=[
                    InterviewMessageData(
                        id=message.id,
                        role=message.role,
                        content=message.content,
                        created_at=_aware(message.created_at),
                    )
                    for message in messages
                ],
                report=row.report,
                verdict=row.verdict,
            )

    async def in_session_attempts(
        self, session_row: InterviewSession
    ) -> list[dict[str, Any]]:
        started_at = _aware(session_row.started_at)
        async with self.session_factory() as session:
            rows = (
                await session.execute(
                    select(Attempt)
                    .where(Attempt.question_slug == session_row.question_slug)
                    .order_by(Attempt.id.desc())
                    .limit(50)
                )
            ).scalars().all()
        attempts = [
            row for row in rows if _aware(row.created_at) >= started_at
        ][:5]
        return [
            {
                "mode": row.mode,
                "status": row.status,
                "passed": row.passed,
                "total": row.total,
            }
            for row in attempts
        ]

    def _question_context(self, question: Question) -> str:
        meta = question.meta
        lines = [f"Engine: {meta.engine or 'python'}"]
        if meta.function_name:
            signature = ", ".join(
                f"{parameter.name}: {parameter.type}"
                for parameter in meta.parameters
            )
            result = f" -> {meta.return_type}" if meta.return_type else ""
            lines.append(f"Entry point: `{meta.function_name}({signature}){result}`")
        if meta.engine == "sql":
            lines.append("Submit a single SELECT or WITH ... SELECT query.")
        return "\n".join(lines)

    def _chat_system(
        self,
        session_row: InterviewSession,
        question: Question,
        code: str,
        attempts: list[dict[str, Any]],
        elapsed_s: int,
    ) -> str:
        attempt_text = "\n".join(
            f"- {item['mode']} {item['status']} "
            f"{item['passed']}/{item['total']}"
            for item in attempts
        ) or "No in-session attempts yet."
        language = "sql" if question.meta.engine == "sql" else "python"
        return (
            f"You are a data engineering interviewer conducting a "
            f"{session_row.difficulty} {session_row.track} coding interview. "
            "Assess and coach; do not solve.\n"
            "- Ask clarifying questions and probe the candidate's reasoning.\n"
            "- Do not provide a complete solution or pasteable code; nudge with "
            "questions.\n"
            "- Ask about correctness, complexity, edge cases, and trade-offs.\n"
            "- One question at a time, under 120 words.\n"
            "- Deterministic tests are authoritative; never invent or reveal "
            "hidden tests.\n"
            f"# Question\n{question.statement}\n"
            f"{self._question_context(question)}\n"
            f"# Time\n{elapsed_s // 60} of {session_row.time_limit_s // 60} "
            "minutes used.\n"
            f"# Candidate code\n```{language}\n{code[:6000]}\n```\n"
            f"# In-session attempts\n{attempt_text}\n"
        )

    async def stream(
        self, session_id: int, message: str, code: str = ""
    ) -> AsyncIterator[dict[str, object]]:
        async with self.session_factory() as session:
            row = await session.get(InterviewSession, session_id)
            if row is None:
                raise KeyError(session_id)
            if row.status != "active":
                raise InterviewClosedError("interview is finished")
            if isinstance(self.provider, DisabledProvider):
                yield {"type": "error", "message": "interviewer is not configured"}
                return
            question = self.content.question(row.question_slug)
            history = (
                await session.execute(
                    select(InterviewMessage)
                    .where(InterviewMessage.session_id == session_id)
                    .order_by(InterviewMessage.id)
                )
            ).scalars().all()
            attempts = await self.in_session_attempts(row)
            elapsed = max(
                0,
                int(
                    (datetime.now(UTC) - _aware(row.started_at)).total_seconds()
                ),
            )
            system = self._chat_system(row, question, code, attempts, elapsed)
            payload = [
                {"role": item.role, "content": item.content}
                for item in history[-12:]
            ]
            session.add(
                InterviewMessage(
                    session_id=session_id,
                    role="user",
                    content=message,
                    created_at=datetime.now(UTC),
                )
            )
            await session.commit()
            payload.append({"role": "user", "content": message})
            parts: list[str] = []
            try:
                async for chunk in self.provider.stream(system, payload):
                    parts.append(chunk)
                    yield {"type": "delta", "text": chunk}
            except Exception as exc:  # noqa: BLE001 - surface a safe SSE error
                yield {"type": "error", "message": str(exc)}
                return
            session.add(
                InterviewMessage(
                    session_id=session_id,
                    role="assistant",
                    content="".join(parts),
                    created_at=datetime.now(UTC),
                )
            )
            await session.commit()
            yield {"type": "done"}

    def _report_system(
        self,
        session_row: InterviewSession,
        question: Question,
        code: str,
        attempts: list[dict[str, Any]],
        elapsed_s: int,
        messages: list[InterviewMessage],
    ) -> str:
        attempt_text = "\n".join(
            f"- {item['mode']} {item['status']} "
            f"{item['passed']}/{item['total']}"
            for item in attempts
        ) or "No in-session attempts."
        transcript = "\n".join(
            f"{item.role}: {item.content[:1500]}" for item in messages[-20:]
        )
        language = "sql" if question.meta.engine == "sql" else "python"
        return (
            "You are writing a written interview report for the candidate. "
            "Use Markdown. Start with exactly one line: `Verdict: Strong`, "
            "`Verdict: Solid`, or `Verdict: Needs work`.\n"
            "Sections: ## What went well, ## What to improve, ## Complexity, "
            "## Follow-up questions, ## Next step. Be specific and concise. "
            "Never invent hidden test details.\n"
            f"# Question\n{question.statement}\n"
            f"{self._question_context(question)}\n"
            f"# Time\n{elapsed_s // 60} of {session_row.time_limit_s // 60} "
            "minutes.\n"
            f"# Attempts\n{attempt_text}\n"
            f"# Final code\n```{language}\n{code[:6000]}\n```\n"
            f"# Transcript\n{transcript}\n"
        )

    def _fallback_report(
        self, attempts: list[dict[str, Any]], elapsed_s: int
    ) -> str:
        passed = any(item["status"] == "passed" for item in attempts)
        verdict = "Solid" if passed else "Needs work"
        return (
            f"Verdict: {verdict}\n\n"
            "## What went well\n"
            f"You used {len(attempts)} attempt(s) in "
            f"{elapsed_s // 60} minute(s).\n\n"
            "## What to improve\n"
            "The interviewer model is not configured, so this report is "
            "limited to run facts.\n\n"
            "## Complexity\n"
            "State the time and space complexity of your final approach.\n\n"
            "## Follow-up questions\n"
            "- What is the time and space complexity of your final approach?\n"
            "- Which edge case would you test first?\n\n"
            "## Next step\n"
            "Re-run your final solution and write down the invariant it "
            "maintains.\n"
        )

    async def finish(self, session_id: int, code: str = "") -> InterviewReport:
        async with self.session_factory() as session:
            row = await session.get(InterviewSession, session_id)
            if row is None:
                raise KeyError(session_id)
            if row.status == "finished" and row.report:
                return InterviewReport(
                    report=row.report,
                    verdict=row.verdict or parse_verdict(row.report),
                    status=row.status,
                )
            question = self.content.question(row.question_slug)
            messages = (
                await session.execute(
                    select(InterviewMessage)
                    .where(InterviewMessage.session_id == session_id)
                    .order_by(InterviewMessage.id)
                )
            ).scalars().all()
            attempts = await self.in_session_attempts(row)
            elapsed = max(
                0,
                int(
                    (datetime.now(UTC) - _aware(row.started_at)).total_seconds()
                ),
            )
            if isinstance(self.provider, DisabledProvider):
                report = self._fallback_report(attempts, elapsed)
            else:
                system = self._report_system(
                    row, question, code, attempts, elapsed, list(messages)
                )
                parts: list[str] = []
                failed = False
                try:
                    async for chunk in self.provider.stream(
                        system, [{"role": "user", "content": "Write the report."}]
                    ):
                        parts.append(chunk)
                except Exception:  # noqa: BLE001 - fall back on provider error
                    failed = True
                partial = "".join(parts).strip()
                if failed or not partial:
                    fallback = self._fallback_report(attempts, elapsed)
                    report = (
                        fallback
                        if not partial
                        else f"{partial}\n\n---\n\n{fallback}"
                    )
                else:
                    report = partial
            row.report = report
            row.verdict = parse_verdict(report)
            row.status = "finished"
            row.finished_at = datetime.now(UTC)
            await session.commit()
            return InterviewReport(
                report=report, verdict=row.verdict, status="finished"
            )


_VERDICT_RE = re.compile(
    r"^\W*verdict\W*[:\-]\s*(strong|solid|needs work)\b",
    re.IGNORECASE | re.MULTILINE,
)


def parse_verdict(text: str) -> str:
    match = _VERDICT_RE.search(text)
    if not match:
        return "needs_work"
    value = match.group(1).lower()
    return "needs_work" if value == "needs work" else value
