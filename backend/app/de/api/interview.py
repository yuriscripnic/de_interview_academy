"""Interview session endpoints."""

import json
from collections.abc import AsyncIterator
from datetime import UTC, datetime

from fastapi import APIRouter, Body, Depends, HTTPException
from fastapi.responses import StreamingResponse

from app.de.api.deps import get_interview_service, get_tutor_provider
from app.de.schemas.interview import (
    InterviewChatRequest,
    InterviewCreateRequest,
    InterviewFinishRequest,
    InterviewMessageOut,
    InterviewQuestionOut,
    InterviewReportOut,
    InterviewSessionDetailOut,
    InterviewSessionOut,
)
from app.de.services.interview import InterviewQuestion, InterviewService
from app.shared.services.tutor_providers import DisabledProvider, TutorProvider

router = APIRouter(prefix="/api/de/interview", tags=["interview"])


def _aware(value: datetime) -> datetime:
    return value if value.tzinfo is not None else value.replace(tzinfo=UTC)


def _question_out(question: InterviewQuestion) -> InterviewQuestionOut:
    return InterviewQuestionOut(
        slug=question.slug,
        title=question.title,
        statement=question.statement,
        engine=question.engine,
        starter_code=question.starter_code,
        difficulty=question.difficulty,
    )


async def _sse(events: AsyncIterator[dict[str, object]]) -> AsyncIterator[str]:
    async for event in events:
        yield f"data: {json.dumps(event)}\n\n"


@router.post("/sessions", response_model=InterviewSessionOut)
async def create_session(
    request: InterviewCreateRequest,
    service: InterviewService = Depends(get_interview_service),
) -> InterviewSessionOut:
    try:
        started = await service.start(
            track=request.track,
            difficulty=request.difficulty,
            time_limit_s=request.time_limit_s,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return InterviewSessionOut(
        session_id=started.session_id,
        question=_question_out(started.question),
        track=started.track,
        difficulty=started.difficulty,
        time_limit_s=started.time_limit_s,
        started_at=started.started_at,
        status=started.status,
    )


@router.get("/sessions/{session_id}", response_model=InterviewSessionDetailOut)
async def session_detail(
    session_id: int,
    service: InterviewService = Depends(get_interview_service),
) -> InterviewSessionDetailOut:
    try:
        history = await service.history(session_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="interview not found") from exc
    return InterviewSessionDetailOut(
        session_id=history.session_id,
        question=_question_out(history.question),
        track=history.track,
        difficulty=history.difficulty,
        time_limit_s=history.time_limit_s,
        started_at=history.started_at,
        finished_at=history.finished_at,
        status=history.status,
        messages=[
            InterviewMessageOut(
                id=message.id,
                role=message.role,
                content=message.content,
                created_at=message.created_at,
            )
            for message in history.messages
        ],
        report=history.report,
        verdict=history.verdict,
    )


@router.post("/sessions/{session_id}/chat")
async def chat(
    session_id: int,
    request: InterviewChatRequest,
    service: InterviewService = Depends(get_interview_service),
    provider: TutorProvider = Depends(get_tutor_provider),
) -> StreamingResponse:
    try:
        history = await service.history(session_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="interview not found") from exc
    if history.status != "active":
        raise HTTPException(status_code=409, detail="interview is finished")
    if isinstance(provider, DisabledProvider):
        raise HTTPException(
            status_code=503, detail="interviewer is not configured"
        )
    return StreamingResponse(
        _sse(service.stream(session_id, request.message, request.code)),
        media_type="text/event-stream",
    )


@router.post("/sessions/{session_id}/finish", response_model=InterviewReportOut)
async def finish(
    session_id: int,
    request: InterviewFinishRequest | None = Body(default=None),
    service: InterviewService = Depends(get_interview_service),
) -> InterviewReportOut:
    code = request.code if request is not None else ""
    try:
        result = await service.finish(session_id, code)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="interview not found") from exc
    return InterviewReportOut(
        report=result.report, verdict=result.verdict, status=result.status
    )
