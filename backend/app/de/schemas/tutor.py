from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class TutorMessageOut(BaseModel):
    id: int
    role: str
    content: str
    created_at: datetime


class TutorChatRequest(BaseModel):
    message: str
    code: str = ""
    mode: Literal["chat", "debrief"] = "chat"
    attempt_id: int | None = None
