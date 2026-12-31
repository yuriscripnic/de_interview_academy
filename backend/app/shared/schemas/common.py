from pydantic import BaseModel


class HealthOut(BaseModel):
    status: str
    version: str


class MetaOut(BaseModel):
    app_version: str
    tutor_enabled: bool
    tutor_provider: str
    tutor_model: str


ConfigOut = MetaOut
