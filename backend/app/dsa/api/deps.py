"""DSA FastAPI dependencies."""

from collections.abc import AsyncIterator
from datetime import tzinfo

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.dsa.content.registry import ContentRegistry
from app.dsa.playground.loader import PlaygroundRegistry
from app.dsa.services.interview import InterviewService
from app.dsa.services.playground import PlaygroundService
from app.dsa.services.playground_tutor import PlaygroundTutorService
from app.dsa.services.progress import ProgressService
from app.shared.services.tutor_providers import TutorProvider


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_content(request: Request) -> ContentRegistry:
    return request.app.state.dsa_content


def get_playground(request: Request) -> PlaygroundRegistry:
    return request.app.state.dsa_playground


def get_timezone(request: Request) -> tzinfo:
    return request.app.state.timezone


async def get_session(request: Request) -> AsyncIterator[AsyncSession]:
    async with request.app.state.dsa_session_factory() as session:
        yield session


def get_progress_service(
    content: ContentRegistry = Depends(get_content),
    session: AsyncSession = Depends(get_session),
    timezone: tzinfo = Depends(get_timezone),
) -> ProgressService:
    return ProgressService(session, content, timezone)


def get_tutor_provider(request: Request) -> TutorProvider:
    return request.app.state.tutor_provider


def get_interview_service(
    request: Request,
    session: AsyncSession = Depends(get_session),
    content: ContentRegistry = Depends(get_content),
) -> InterviewService:
    return InterviewService(session, content, request.app.state.tutor_provider)


def get_playground_service(
    playground: PlaygroundRegistry = Depends(get_playground),
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> PlaygroundService:
    return PlaygroundService(session, playground, settings)


def get_playground_tutor_service(
    playground: PlaygroundRegistry = Depends(get_playground),
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
    provider: TutorProvider = Depends(get_tutor_provider),
    content: ContentRegistry = Depends(get_content),
) -> PlaygroundTutorService:
    return PlaygroundTutorService(
        session,
        playground,
        provider,
        settings.tutor_max_context_tokens,
        techniques=content.techniques(),
    )
