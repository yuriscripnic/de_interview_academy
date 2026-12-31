from datetime import datetime

from pydantic import BaseModel

from app.shared.schemas.profile import ProfileOut
from app.shared.schemas.run import (
    CaseOut,
    CodeDraftRequest,
    RunErrorOut,
    RunRequest,
    RunSummaryOut,
)


class ProgressOut(BaseModel):
    problem_slug: str
    mastery_state: str
    best_solve_hint_level: int | None
    max_hint_level: int
    solve_count: int
    first_solved_at: datetime | None


class RunResponse(BaseModel):
    attempt_id: int
    status: str
    cases: list[CaseOut]
    summary: RunSummaryOut
    xp_awarded: int
    mistake_type: str | None
    profile: ProfileOut
    progress: ProgressOut
    error: RunErrorOut | None = None
    stdout: str = ""
    stderr: str = ""


class MistakeRequest(BaseModel):
    attempt_id: int
    type: str
    note: str | None = None


class MistakeOut(BaseModel):
    id: int
    problem_slug: str
    attempt_id: int | None
    type: str
    source: str
    note: str | None


__all__ = [
    "CaseOut",
    "CodeDraftRequest",
    "MistakeOut",
    "MistakeRequest",
    "ProgressOut",
    "RunErrorOut",
    "RunRequest",
    "RunResponse",
    "RunSummaryOut",
]
