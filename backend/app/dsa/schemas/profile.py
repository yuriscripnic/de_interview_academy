from datetime import datetime

from pydantic import BaseModel

from app.dsa.schemas.catalog import PatternOut
from app.shared.schemas.profile import ProfileOut


class RecentAttemptOut(BaseModel):
    id: int
    problem_slug: str
    problem_title: str
    mode: str
    status: str
    passed: int
    total: int
    created_at: datetime


class DashboardOut(BaseModel):
    profile: ProfileOut
    patterns: list[PatternOut]
    recent_attempts: list[RecentAttemptOut]
    continue_problem: str | None
    weakest_pattern: str | None
