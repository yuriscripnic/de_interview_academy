"""Health and configuration endpoints."""

from fastapi import APIRouter, Request

from app.shared.schemas.common import ConfigOut, HealthOut, MetaOut
from app.shared.services.tutor_providers import DisabledProvider

router = APIRouter(prefix="/api", tags=["meta"])


def _meta(request: Request) -> MetaOut:
    settings = request.app.state.settings
    provider = request.app.state.tutor_provider
    model = (
        settings.openai_model
        if settings.tutor_provider == "openai"
        else settings.tutor_model
    )
    return MetaOut(
        app_version=settings.app_version,
        tutor_enabled=not isinstance(provider, DisabledProvider),
        tutor_provider=settings.tutor_provider,
        tutor_model=model,
    )


@router.get("/health", response_model=HealthOut)
def health(request: Request) -> HealthOut:
    return HealthOut(status="ok", version=request.app.state.settings.app_version)


@router.get("/meta", response_model=MetaOut)
def meta(request: Request) -> MetaOut:
    return _meta(request)


@router.get("/config", response_model=ConfigOut)
def config(request: Request) -> ConfigOut:
    return _meta(request)
