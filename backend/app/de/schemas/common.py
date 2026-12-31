from pydantic import BaseModel


class SourceRefOut(BaseModel):
    name: str
    ref: str
    url: str | None = None
    attribution: str | None = None


class MetaOut(BaseModel):
    app_version: str
    tutor_enabled: bool
    tutor_provider: str
    tutor_model: str
