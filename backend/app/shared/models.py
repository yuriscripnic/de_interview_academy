from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.db.base import SharedBase


def utcnow() -> datetime:
    return datetime.now(UTC)


class LeetCodeQuestion(SharedBase):
    __tablename__ = "leetcode_questions"

    slug: Mapped[str] = mapped_column(String(255), primary_key=True)
    frontend_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    title: Mapped[str] = mapped_column(String(512))
    difficulty: Mapped[str] = mapped_column(String(16))
    tags_json: Mapped[str] = mapped_column(Text, default="[]", server_default="[]")
    ac_rate: Mapped[float | None] = mapped_column(Float, nullable=True)
    paid_only: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    study_plans_json: Mapped[str] = mapped_column(Text, default="[]", server_default="[]")
    statement_markdown: Mapped[str | None] = mapped_column(Text, nullable=True)
    example_testcases: Mapped[str | None] = mapped_column(Text, nullable=True)
    user_status: Mapped[str | None] = mapped_column(String(16), nullable=True)
    source_url: Mapped[str] = mapped_column(String(512))
    fetched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
