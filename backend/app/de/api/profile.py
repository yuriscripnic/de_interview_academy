"""Profile and dashboard endpoints."""

from dataclasses import asdict

from fastapi import APIRouter, Depends

from app.de.api.catalog import track_summary_out
from app.de.api.deps import get_progress_service
from app.de.schemas.profile import (
    ConceptReviewsOut,
    ContinueQuestionOut,
    DashboardOut,
    ProfileOut,
    RecentActivityOut,
)
from app.de.services.progress import ProgressService

router = APIRouter(prefix="/api/de", tags=["profile"])


@router.get("/profile", response_model=ProfileOut)
async def get_profile(
    service: ProgressService = Depends(get_progress_service),
) -> ProfileOut:
    return ProfileOut(**asdict(await service.profile()))


@router.get("/dashboard", response_model=DashboardOut)
async def get_dashboard(
    service: ProgressService = Depends(get_progress_service),
) -> DashboardOut:
    view = await service.dashboard()
    return DashboardOut(
        profile=ProfileOut(**asdict(view.profile)),
        tracks=[track_summary_out(track) for track in view.tracks],
        continue_question=(
            ContinueQuestionOut(**asdict(view.continue_question))
            if view.continue_question is not None
            else None
        ),
        recent_activity=[
            RecentActivityOut(**asdict(activity)) for activity in view.recent_activity
        ],
        concept_reviews=ConceptReviewsOut(**asdict(view.concept_reviews)),
    )
