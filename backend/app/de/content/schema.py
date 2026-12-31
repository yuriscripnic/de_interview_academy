"""Pydantic models for authored DE Academy content."""

import warnings
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

warnings.filterwarnings(
    "ignore",
    message=r'Field name .* shadows an attribute in parent "BaseModel".*',
    category=UserWarning,
)

Difficulty = Literal["beginner", "intermediate", "advanced"]
Engine = Literal["python", "sql", "pyspark"]
QuestionType = Literal["coding", "conceptual"]


class TopicSpec(BaseModel):
    slug: str
    title: str
    description: str


class TrackContent(BaseModel):
    slug: str
    title: str
    description: str
    topics: list[TopicSpec]
    notes: list[str] = Field(default_factory=list)
    order: int


class ParameterSpec(BaseModel):
    name: str
    type: str


class SourceRef(BaseModel):
    name: str
    ref: str
    url: str | None = None
    attribution: str | None = None


class QuestionMeta(BaseModel):
    slug: str
    title: str
    track: str
    topic: str
    type: QuestionType
    difficulty: Difficulty
    estimated_minutes: int = Field(gt=0)
    tags: list[str] = Field(default_factory=list)
    source: SourceRef | None = None
    engine: Engine | None = None
    function_name: str | None = None
    parameters: list[ParameterSpec] = Field(default_factory=list)
    return_type: str | None = None
    time_complexity: str | None = None
    space_complexity: str | None = None


class Hint(BaseModel):
    level: int = Field(ge=1, le=4)
    text: str = Field(min_length=1)


class TestCase(BaseModel):
    name: str
    args: list[Any]
    expected: Any
    visible: bool = False


class OperationCase(BaseModel):
    name: str
    ops: list[list[Any]]
    expected: list[Any]
    visible: bool = False


class SqlTestCase(BaseModel):
    name: str
    expected: list[list[Any]]
    visible: bool = False
    order_matters: bool = False
    schema: str | None = None  # type: ignore[assignment]


class SqlTests(BaseModel):
    schema: str = Field(min_length=1)  # type: ignore[assignment]
    cases: list[SqlTestCase]


class SparkTable(BaseModel):
    schema: list[tuple[str, str]]  # type: ignore[assignment]
    rows: list[list[Any]]


class SparkTableArg(BaseModel):
    model_config = ConfigDict(extra="forbid")
    table: str


class SparkValueArg(BaseModel):
    model_config = ConfigDict(extra="forbid")
    value: Any


SparkCallArg = SparkTableArg | SparkValueArg


class SparkTestCase(BaseModel):
    name: str
    call: dict[str, SparkCallArg]
    expected: Any
    visible: bool = False
    order_matters: bool = False


class SparkTests(BaseModel):
    tables: dict[str, SparkTable]
    cases: list[SparkTestCase]


class Question(BaseModel):
    meta: QuestionMeta
    statement: str
    approach: str | None = None
    hints: list[Hint] = Field(default_factory=list)
    starter_code: str | None = None
    reference_code: str | None = None
    cases: list[TestCase] = Field(default_factory=list)
    operations: list[OperationCase] = Field(default_factory=list)
    visible_test_script: str | None = None
    hidden_test_script: str | None = None
    sql_tests: SqlTests | None = None
    spark_tests: SparkTests | None = None
    answer: str | None = None


class QuizOption(BaseModel):
    text: str = Field(min_length=1)
    correct: bool = False


class QuizItem(BaseModel):
    id: str
    prompt: str = Field(min_length=1)
    options: list[QuizOption]
    explanation: str = Field(min_length=1)
    multi: bool = False
    community_recall: bool = False
    source: SourceRef | None = None


class QuizBank(BaseModel):
    slug: str
    title: str
    track: str
    description: str
    items: list[QuizItem]


class ContentBundle(BaseModel):
    tracks: dict[str, TrackContent]
    questions: dict[str, Question]
    quizzes: dict[str, QuizBank]
