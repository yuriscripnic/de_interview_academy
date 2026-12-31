"""Streaming tutor endpoints."""

import json
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from app.config import Settings
from app.de.api.deps import (
    get_content,
    get_progress_service,
    get_settings,
    get_tutor_provider,
)
from app.de.content.registry import ContentRegistry
from app.de.schemas.tutor import TutorChatRequest, TutorMessageOut
from app.de.services.progress import ProgressService
from app.de.services.tutor import TutorService
from app.shared.services.tutor_providers import DisabledProvider, TutorProvider

router = APIRouter(prefix="/api/de", tags=["tutor"])


def _aware(value: datetime) -> datetime:
    return value if value.tzinfo is not None else value.replace(tzinfo=UTC)


def _service(
    content: ContentRegistry,
    progress: ProgressService,
    provider: TutorProvider,
    settings: Settings,
) -> TutorService:
    return TutorService(
        content, progress, provider, settings.tutor_max_context_tokens
    )


@router.get("/questions/{slug}/messages", response_model=list[TutorMessageOut])
async def list_messages(
    slug: str,
    content: ContentRegistry = Depends(get_content),
    progress: ProgressService = Depends(get_progress_service),
    settings: Settings = Depends(get_settings),
    provider: TutorProvider = Depends(get_tutor_provider),
) -> list[TutorMessageOut]:
    try:
        content.question(slug)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="question not found") from exc
    service = _service(content, progress, provider, settings)
    rows = await service.messages(slug)
    return [
        TutorMessageOut(
            id=row.id,
            role=row.role,
            content=row.content,
            created_at=_aware(row.created_at),
        )
        for row in rows
    ]


@router.post("/questions/{slug}/messages")
async def chat(
    slug: str,
    request: TutorChatRequest,
    content: ContentRegistry = Depends(get_content),
    progress: ProgressService = Depends(get_progress_service),
    settings: Settings = Depends(get_settings),
    provider: TutorProvider = Depends(get_tutor_provider),
) -> StreamingResponse:
    try:
        content.question(slug)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="question not found") from exc
    if isinstance(provider, DisabledProvider):
        raise HTTPException(status_code=503, detail="tutor is not configured")
    service = _service(content, progress, provider, settings)

    async def events():
        async for event in service.stream(
            slug,
            request.code,
            request.message,
            mode=request.mode,
            attempt_id=request.attempt_id,
        ):
            yield f"data: {json.dumps(event)}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream")


@router.delete("/questions/{slug}/messages", status_code=204)
async def clear_messages(
    slug: str,
    content: ContentRegistry = Depends(get_content),
    progress: ProgressService = Depends(get_progress_service),
    settings: Settings = Depends(get_settings),
    provider: TutorProvider = Depends(get_tutor_provider),
) -> None:
    try:
        content.question(slug)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="question not found") from exc
    service = _service(content, progress, provider, settings)
    await service.clear(slug)
