from pydantic import BaseModel

from app.de.schemas.common import SourceRefOut


class QuizOptionOut(BaseModel):
    text: str
    correct: bool


class QuizItemOut(BaseModel):
    id: str
    prompt: str
    options: list[QuizOptionOut]
    explanation: str
    multi: bool
    community_recall: bool
    source: SourceRefOut | None


class QuizBankSummaryOut(BaseModel):
    slug: str
    title: str
    track: str
    description: str
    item_count: int


class QuizBankOut(BaseModel):
    slug: str
    title: str
    track: str
    description: str
    items: list[QuizItemOut]
