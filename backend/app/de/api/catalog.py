"""Track catalog endpoints."""

from fastapi import APIRouter, Depends, HTTPException

from app.de.api.deps import get_progress_service
from app.de.schemas.catalog import (
    QuestionSummaryOut,
    TopicSummaryOut,
    TrackDetailOut,
    TrackSummaryOut,
)
from app.de.services.progress import ProgressService, TopicCount, TrackSummary

router = APIRouter(prefix="/api/de", tags=["catalog"])


def topic_out(topic: TopicCount) -> TopicSummaryOut:
    return TopicSummaryOut(
        slug=topic.slug,
        title=topic.title,
        description=topic.description,
        question_count=topic.question_count,
    )


def track_summary_out(summary: TrackSummary) -> TrackSummaryOut:
    return TrackSummaryOut(
        slug=summary.slug,
        title=summary.title,
        description=summary.description,
        order=summary.order,
        topics=[topic_out(topic) for topic in summary.topics],
        total_questions=summary.total_questions,
        mastered=summary.mastered,
        solved_with_hints=summary.solved_with_hints,
        in_progress=summary.in_progress,
    )


@router.get("/tracks", response_model=list[TrackSummaryOut])
async def list_tracks(
    service: ProgressService = Depends(get_progress_service),
) -> list[TrackSummaryOut]:
    return [track_summary_out(summary) for summary in await service.track_summaries()]


@router.get("/tracks/{track}", response_model=TrackDetailOut)
async def get_track(
    track: str,
    service: ProgressService = Depends(get_progress_service),
) -> TrackDetailOut:
    try:
        track_content = service.content.track(track)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="track not found") from exc
    summaries = {summary.slug: summary for summary in await service.track_summaries()}
    summary = summaries[track_content.slug]
    questions: list[QuestionSummaryOut] = []
    for question in service.content.questions_for_track(track_content.slug):
        progress = await service.progress_for(question.meta.slug)
        questions.append(
            QuestionSummaryOut(
                slug=question.meta.slug,
                title=question.meta.title,
                type=question.meta.type,
                engine=question.meta.engine,
                difficulty=question.meta.difficulty,
                topic=question.meta.topic,
                estimated_minutes=question.meta.estimated_minutes,
                mastery_state=progress.mastery_state,
                has_source=question.meta.source is not None,
            )
        )
    return TrackDetailOut(
        slug=track_content.slug,
        title=track_content.title,
        description=track_content.description,
        order=track_content.order,
        topics=[topic_out(topic) for topic in summary.topics],
        questions=questions,
    )
