"""Question detail, hints, run/submit, approach, concepts, and mistakes."""

from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException

from app.config import Settings
from app.de.api.deps import get_progress_service, get_settings
from app.de.content.schema import Question
from app.de.schemas.common import SourceRefOut
from app.de.schemas.profile import ProfileOut
from app.de.schemas.run import (
    ApproachOut,
    CodeDraftRequest,
    ConceptRateRequest,
    ConceptRevealOut,
    ConceptReviewOut,
    HintOut,
    MistakeOut,
    MistakeRequest,
    ParameterOut,
    ProgressOut,
    QuestionDetailOut,
    RunRequest,
    RunResponse,
    RunSummaryOut,
)
from app.de.services import grading
from app.de.services.progress import (
    ConceptReviewInfo,
    HintOrderError,
    ProgressInfo,
    ProgressService,
)

router = APIRouter(prefix="/api/de", tags=["questions"])

MAX_CODE_BYTES = 64 * 1024


def _question_or_404(service: ProgressService, slug: str) -> Question:
    try:
        return service.content.question(slug)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="question not found") from exc


def _progress_out(info: ProgressInfo) -> ProgressOut:
    return ProgressOut(
        question_slug=info.question_slug,
        mastery_state=info.mastery_state,
        best_solve_hint_level=info.best_solve_hint_level,
        max_hint_level=info.max_hint_level,
        solve_count=info.solve_count,
        first_solved_at=info.first_solved_at,
        last_pass_at=info.last_pass_at,
    )


def _concept_review_out(info: ConceptReviewInfo) -> ConceptReviewOut:
    return ConceptReviewOut(**asdict(info))


@router.get("/questions/{slug}", response_model=QuestionDetailOut)
async def get_question(
    slug: str,
    service: ProgressService = Depends(get_progress_service),
) -> QuestionDetailOut:
    question = _question_or_404(service, slug)
    meta = question.meta
    info = await service.progress_for(slug)
    hints_revealed = [
        HintOut(level=hint.level, text=hint.text)
        for hint in question.hints
        if hint.level <= info.max_hint_level
    ]
    approach_available = (
        info.last_pass_at is not None or info.max_hint_level >= 5
    )
    draft_code = await service.code_draft(slug)
    concept_review: ConceptReviewOut | None = None
    if meta.type == "conceptual":
        review = await service.concept_progress(slug)
        if review is not None:
            concept_review = _concept_review_out(review)
    return QuestionDetailOut(
        slug=meta.slug,
        title=meta.title,
        track=meta.track,
        topic=meta.topic,
        type=meta.type,
        difficulty=meta.difficulty,
        estimated_minutes=meta.estimated_minutes,
        tags=meta.tags,
        source=(
            SourceRefOut(**meta.source.model_dump())
            if meta.source is not None
            else None
        ),
        statement=question.statement,
        engine=meta.engine,
        function_name=meta.function_name,
        parameters=[
            ParameterOut(name=parameter.name, type=parameter.type)
            for parameter in meta.parameters
        ],
        return_type=meta.return_type,
        time_complexity=meta.time_complexity,
        space_complexity=meta.space_complexity,
        starter_code=question.starter_code,
        hints_revealed=hints_revealed,
        progress=_progress_out(info),
        approach_available=approach_available,
        last_code=info.last_code,
        draft_code=draft_code,
        concept_review=concept_review,
    )


@router.post("/questions/{slug}/hints/{level}", response_model=HintOut)
async def reveal_hint(
    slug: str,
    level: int,
    service: ProgressService = Depends(get_progress_service),
) -> HintOut:
    question = _question_or_404(service, slug)
    if question.meta.type != "coding":
        raise HTTPException(
            status_code=409, detail="hints are only available for coding questions"
        )
    if level < 1 or level > 5:
        raise HTTPException(
            status_code=422, detail="hint level must be between 1 and 5"
        )
    try:
        text = await service.reveal_hint(slug, level)
    except HintOrderError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return HintOut(level=level, text=text)


@router.post("/questions/{slug}/run", response_model=RunResponse)
async def run_question(
    slug: str,
    request: RunRequest,
    service: ProgressService = Depends(get_progress_service),
    settings: Settings = Depends(get_settings),
) -> RunResponse:
    question = _question_or_404(service, slug)
    if question.meta.type != "coding":
        raise HTTPException(status_code=409, detail="question is not a coding question")
    if len(request.code.encode("utf-8")) > MAX_CODE_BYTES:
        raise HTTPException(status_code=413, detail="solution code exceeds 64 KiB")
    result = await grading.run_question(
        question,
        request.code,
        settings,
        visible_only=request.mode == "run",
    )
    outcome = await service.record_submission(
        question, request.code, request.mode, result
    )
    progress = await service.progress_for(slug)
    passed = sum(1 for case in result.cases if case.passed)
    return RunResponse(
        attempt_id=outcome.attempt_id,
        status=result.status,
        cases=grading.redact_for_client(result.cases),
        summary=RunSummaryOut(
            total=len(result.cases),
            passed=passed,
            failed=len(result.cases) - passed,
            duration_ms=result.duration_ms,
        ),
        xp_awarded=outcome.xp_awarded,
        mistake_type=outcome.mistake_type,
        profile=ProfileOut(**asdict(outcome.profile)),
        progress=_progress_out(progress),
        error=grading.run_error(result),
        stdout=result.stdout,
        stderr=result.stderr,
    )


@router.put("/questions/{slug}/code", status_code=204)
async def save_code_draft(
    slug: str,
    request: CodeDraftRequest,
    service: ProgressService = Depends(get_progress_service),
) -> None:
    question = _question_or_404(service, slug)
    if question.meta.type != "coding":
        raise HTTPException(status_code=409, detail="question is not a coding question")
    if len(request.code.encode("utf-8")) > MAX_CODE_BYTES:
        raise HTTPException(status_code=413, detail="solution code exceeds 64 KiB")
    await service.save_code_draft(slug, request.code)


@router.post("/questions/{slug}/mistakes", response_model=MistakeOut)
async def classify_mistake(
    slug: str,
    request: MistakeRequest,
    service: ProgressService = Depends(get_progress_service),
) -> MistakeOut:
    question = _question_or_404(service, slug)
    if question.meta.type != "coding":
        raise HTTPException(status_code=409, detail="question is not a coding question")
    try:
        mistake = await service.add_manual_mistake(
            slug, request.attempt_id, request.type, request.note
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return MistakeOut(
        id=mistake.id,
        question_slug=mistake.question_slug,
        attempt_id=mistake.attempt_id,
        type=mistake.type,
        source=mistake.source,
        note=mistake.note,
    )


@router.get("/questions/{slug}/approach", response_model=ApproachOut)
async def get_approach(
    slug: str,
    service: ProgressService = Depends(get_progress_service),
) -> ApproachOut:
    question = _question_or_404(service, slug)
    if not question.approach:
        raise HTTPException(status_code=404, detail="approach notes not found")
    info = await service.progress_for(slug)
    if info.last_pass_at is None and info.max_hint_level < 5:
        raise HTTPException(
            status_code=409,
            detail="approach notes unlock after a passing submit or hint level 5",
        )
    return ApproachOut(approach=question.approach)


@router.post("/questions/{slug}/concept/reveal", response_model=ConceptRevealOut)
async def reveal_concept(
    slug: str,
    service: ProgressService = Depends(get_progress_service),
) -> ConceptRevealOut:
    question = _question_or_404(service, slug)
    if question.meta.type != "conceptual":
        raise HTTPException(status_code=409, detail="question is not conceptual")
    try:
        answer = await service.reveal_concept(slug)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    review = await service.concept_progress(slug)
    assert review is not None
    return ConceptRevealOut(answer=answer, review=_concept_review_out(review))


@router.post("/questions/{slug}/concept/rate", response_model=ConceptReviewOut)
async def rate_concept(
    slug: str,
    request: ConceptRateRequest,
    service: ProgressService = Depends(get_progress_service),
) -> ConceptReviewOut:
    question = _question_or_404(service, slug)
    if question.meta.type != "conceptual":
        raise HTTPException(status_code=409, detail="question is not conceptual")
    try:
        review = await service.rate_concept(slug, request.rating)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return _concept_review_out(review)
