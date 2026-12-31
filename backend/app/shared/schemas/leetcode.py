from datetime import datetime

from pydantic import BaseModel


class LeetCodeTagOut(BaseModel):
    name: str
    slug: str


class LeetCodeSummaryOut(BaseModel):
    slug: str
    frontend_id: int | None
    title: str
    difficulty: str
    tags: list[LeetCodeTagOut]
    ac_rate: float | None
    paid_only: bool
    study_plans: list[str]
    user_status: str | None
    has_statement: bool
    source_url: str


class LeetCodeDetailOut(LeetCodeSummaryOut):
    statement_markdown: str | None
    example_testcases: str | None
    fetched_at: datetime


class LeetCodeListOut(BaseModel):
    total: int
    items: list[LeetCodeSummaryOut]
    attribution: str
