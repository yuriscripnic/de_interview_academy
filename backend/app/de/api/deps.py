"""DE FastAPI dependencies."""

from fastapi import Depends, Request

from app.config import Settings
from app.de.content.registry import ContentRegistry
from app.de.services.interview import InterviewService
from app.de.services.progress import ProgressService
from app.shared.services.tutor_providers import TutorProvider


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_content(request: Request) -> ContentRegistry:
    return request.app.state.de_content


def get_progress_service(request: Request) -> ProgressService:
    return request.app.state.de_progress


def get_tutor_provider(request: Request) -> TutorProvider:
    return request.app.state.tutor_provider


def get_interview_service(
    request: Request,
    settings: Settings = Depends(get_settings),
    provider: TutorProvider = Depends(get_tutor_provider),
) -> InterviewService:
    return InterviewService(
        request.app.state.de_content,
        request.app.state.de_progress,
        provider,
        request.app.state.timezone,
        max_context_tokens=settings.tutor_max_context_tokens,
    )
