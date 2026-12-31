from typing import Any, Literal

from pydantic import BaseModel


class CodeDraftRequest(BaseModel):
    code: str


class RunRequest(BaseModel):
    code: str
    mode: Literal["run", "submit"]


class CaseOut(BaseModel):
    name: str
    visible: bool
    passed: bool
    duration_ms: int
    error_type: str | None = None
    error_message: str | None = None
    expected: Any | None = None
    actual: Any | None = None
    traceback: str | None = None
    stdout: str = ""
    stderr: str = ""


class RunSummaryOut(BaseModel):
    total: int
    passed: int
    failed: int
    duration_ms: int


class RunErrorOut(BaseModel):
    type: str
    message: str
    traceback: str | None = None
