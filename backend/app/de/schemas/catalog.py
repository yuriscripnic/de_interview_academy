from pydantic import BaseModel


class TopicSummaryOut(BaseModel):
    slug: str
    title: str
    description: str
    question_count: int


class TrackSummaryOut(BaseModel):
    slug: str
    title: str
    description: str
    order: int
    topics: list[TopicSummaryOut]
    total_questions: int
    mastered: int
    solved_with_hints: int
    in_progress: int


class QuestionSummaryOut(BaseModel):
    slug: str
    title: str
    type: str
    engine: str | None
    difficulty: str
    topic: str
    estimated_minutes: int
    mastery_state: str
    has_source: bool


class TrackDetailOut(BaseModel):
    slug: str
    title: str
    description: str
    order: int
    topics: list[TopicSummaryOut]
    questions: list[QuestionSummaryOut]
