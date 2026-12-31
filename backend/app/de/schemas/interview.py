from datetime import datetime

from pydantic import BaseModel, Field


class InterviewQuestionOut(BaseModel):
    slug: str
    title: str
    statement: str
    engine: str | None
    starter_code: str | None
    difficulty: str


class InterviewSessionOut(BaseModel):
    session_id: int
    question: InterviewQuestionOut
    track: str
    difficulty: str
    time_limit_s: int
    started_at: datetime
    status: str


class InterviewMessageOut(BaseModel):
    id: int
    role: str
    content: str
    created_at: datetime


class InterviewSessionDetailOut(BaseModel):
    session_id: int
    question: InterviewQuestionOut
    track: str
    difficulty: str
    time_limit_s: int
    started_at: datetime
    finished_at: datetime | None
    status: str
    messages: list[InterviewMessageOut]
    report: str | None
    verdict: str | None


class InterviewCreateRequest(BaseModel):
    track: str = "any"
    difficulty: str = "any"
    time_limit_s: int = Field(default=2700, gt=0)


class InterviewChatRequest(BaseModel):
    message: str
    code: str = ""


class InterviewFinishRequest(BaseModel):
    code: str = ""


class InterviewReportOut(BaseModel):
    report: str
    verdict: str
    status: str
