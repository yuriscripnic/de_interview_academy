"""Persistence and filtering for the local LeetCode Bank."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.shared.models import LeetCodeQuestion


@dataclass(frozen=True)
class LeetCodeFilters:
    q: str | None = None
    difficulty: str | None = None
    tag: str | None = None
    plan: str | None = None
    status: str | None = None
    has_statement: bool | None = None
    limit: int = 100
    offset: int = 0


@dataclass(frozen=True)
class LeetCodeQuestionRow:
    slug: str
    frontend_id: int | None
    title: str
    difficulty: str
    tags: list[dict[str, str]]
    ac_rate: float | None
    paid_only: bool
    study_plans: list[str]
    statement_markdown: str | None
    example_testcases: str | None
    user_status: str | None
    source_url: str
    fetched_at: datetime

    @property
    def has_statement(self) -> bool:
        return self.statement_markdown is not None


def _decode_json_list(raw: str | None) -> list:
    if not raw:
        return []
    try:
        value = json.loads(raw)
    except (TypeError, ValueError):
        return []
    return value if isinstance(value, list) else []


def _aware(value: datetime) -> datetime:
    return value if value.tzinfo is not None else value.replace(tzinfo=UTC)


def _row_from_model(model: LeetCodeQuestion) -> LeetCodeQuestionRow:
    return LeetCodeQuestionRow(
        slug=model.slug,
        frontend_id=model.frontend_id,
        title=model.title,
        difficulty=model.difficulty,
        tags=_decode_json_list(model.tags_json),
        ac_rate=model.ac_rate,
        paid_only=bool(model.paid_only),
        study_plans=_decode_json_list(model.study_plans_json),
        statement_markdown=model.statement_markdown,
        example_testcases=model.example_testcases,
        user_status=model.user_status,
        source_url=model.source_url,
        fetched_at=_aware(model.fetched_at),
    )


class LeetCodeBank:
    def __init__(
        self, session_factory: async_sessionmaker[AsyncSession]
    ) -> None:
        self.session_factory = session_factory

    async def upsert_many(self, rows: list[LeetCodeQuestionRow]) -> int:
        if not rows:
            return 0
        async with self.session_factory() as session:
            for row in rows:
                existing = await session.get(LeetCodeQuestion, row.slug)
                payload = {
                    "frontend_id": row.frontend_id,
                    "title": row.title,
                    "difficulty": row.difficulty.lower(),
                    "tags_json": json.dumps(row.tags, ensure_ascii=False),
                    "ac_rate": row.ac_rate,
                    "paid_only": row.paid_only,
                    "study_plans_json": json.dumps(row.study_plans),
                    "statement_markdown": row.statement_markdown,
                    "example_testcases": row.example_testcases,
                    "user_status": row.user_status,
                    "source_url": row.source_url,
                    "fetched_at": row.fetched_at,
                }
                if existing is None:
                    session.add(LeetCodeQuestion(slug=row.slug, **payload))
                else:
                    for key, value in payload.items():
                        setattr(existing, key, value)
            await session.commit()
        return len(rows)

    @staticmethod
    def _matches(row: LeetCodeQuestionRow, filters: LeetCodeFilters) -> bool:
        if filters.q:
            needle = filters.q.lower()
            if needle not in row.title.lower() and needle not in row.slug.lower():
                return False
        if filters.difficulty is not None and row.difficulty != filters.difficulty.lower():
            return False
        if filters.tag is not None and not any(
            isinstance(tag, dict) and tag.get("slug") == filters.tag
            for tag in row.tags
        ):
            return False
        if filters.plan is not None and filters.plan not in row.study_plans:
            return False
        if filters.status is not None and row.user_status != filters.status:
            return False
        return not (
            filters.has_statement is not None
            and row.has_statement != filters.has_statement
        )

    async def list_questions(
        self, filters: LeetCodeFilters
    ) -> tuple[int, list[LeetCodeQuestionRow]]:
        async with self.session_factory() as session:
            models = (
                await session.execute(select(LeetCodeQuestion))
            ).scalars().all()
        rows = [_row_from_model(model) for model in models]
        filtered = [row for row in rows if self._matches(row, filters)]
        filtered.sort(
            key=lambda row: (
                row.frontend_id is None,
                row.frontend_id if row.frontend_id is not None else 0,
                row.title,
            )
        )
        total = len(filtered)
        offset = max(0, filters.offset)
        limit = max(0, filters.limit)
        return total, filtered[offset : offset + limit]

    async def get_question(self, slug: str) -> LeetCodeQuestionRow | None:
        async with self.session_factory() as session:
            model = await session.get(LeetCodeQuestion, slug)
            return _row_from_model(model) if model is not None else None

    async def count(self) -> int:
        async with self.session_factory() as session:
            return int(
                (
                    await session.execute(
                        select(func.count()).select_from(LeetCodeQuestion)
                    )
                ).scalar_one()
            )
