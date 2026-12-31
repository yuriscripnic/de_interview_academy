from datetime import datetime
from typing import Literal

from pydantic import BaseModel

from app.de.schemas.common import SourceRefOut
from app.shared.schemas.profile import ProfileOut
from app.shared.schemas.run import (
    CaseOut,
    CodeDraftRequest,
    RunErrorOut,
    RunRequest,
    RunSummaryOut,
)


class HintOut(BaseModel):
    level: int
    text: str


class ParameterOut(BaseModel):
    name: str
    type: str


class ProgressOut(BaseModel):
    question_slug: str
    mastery_state: str
    best_solve_hint_level: int | None
    max_hint_level: int
    solve_count: int
    first_solved_at: datetime | None
    last_pass_at: datetime | None


class ConceptReviewOut(BaseModel):
    question_slug: str
    reveal_count: int
    first_revealed_at: datetime | None
    last_revealed_at: datetime | None
    rating: str | None


class QuestionDetailOut(BaseModel):
    slug: str
    title: str
    track: str
    topic: str
    type: str
    difficulty: str
    estimated_minutes: int
    tags: list[str]
    source: SourceRefOut | None
    statement: str
    engine: str | None
    function_name: str | None
    parameters: list[ParameterOut]
    return_type: str | None
    time_complexity: str | None
    space_complexity: str | None
    starter_code: str | None
    hints_revealed: list[HintOut]
    progress: ProgressOut
    approach_available: bool
    last_code: str | None
    draft_code: str | None = None
    concept_review: ConceptReviewOut | None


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
    question_slug: str
    attempt_id: int | None
    type: str
    source: str
    note: str | None


class ApproachOut(BaseModel):
    approach: str


class ConceptRevealOut(BaseModel):
    answer: str
    review: ConceptReviewOut


class ConceptRateRequest(BaseModel):
    rating: Literal["got-it", "needs-review"]


__all__ = [
    "ApproachOut",
    "CaseOut",
    "CodeDraftRequest",
    "ConceptRateRequest",
    "ConceptRevealOut",
    "ConceptReviewOut",
    "HintOut",
    "MistakeOut",
    "MistakeRequest",
    "ParameterOut",
    "ProgressOut",
    "QuestionDetailOut",
    "RunErrorOut",
    "RunRequest",
    "RunResponse",
    "RunSummaryOut",
]
