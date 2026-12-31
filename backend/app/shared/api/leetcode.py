"""Local LeetCode Bank query endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.deps import get_leetcode_bank
from app.shared.schemas.leetcode import (
    LeetCodeDetailOut,
    LeetCodeListOut,
    LeetCodeSummaryOut,
    LeetCodeTagOut,
)
from app.shared.services.leetcode_bank import LeetCodeBank, LeetCodeFilters, LeetCodeQuestionRow

router = APIRouter(prefix="/api/leetcode", tags=["leetcode"])

ATTRIBUTION = "Fetched from LeetCode for personal study use; not original content."


def _summary(row: LeetCodeQuestionRow) -> LeetCodeSummaryOut:
    return LeetCodeSummaryOut(
        slug=row.slug,
        frontend_id=row.frontend_id,
        title=row.title,
        difficulty=row.difficulty,
        tags=[
            LeetCodeTagOut(
                name=str(tag.get("name", "")),
                slug=str(tag.get("slug", "")),
            )
            for tag in row.tags
            if isinstance(tag, dict)
        ],
        ac_rate=row.ac_rate,
        paid_only=row.paid_only,
        study_plans=row.study_plans,
        user_status=row.user_status,
        has_statement=row.has_statement,
        source_url=row.source_url,
    )


@router.get("/questions", response_model=LeetCodeListOut)
async def list_questions(
    q: str | None = None,
    difficulty: str | None = None,
    tag: str | None = None,
    plan: str | None = None,
    status: str | None = None,
    has_statement: bool | None = None,
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    bank: LeetCodeBank = Depends(get_leetcode_bank),
) -> LeetCodeListOut:
    total, rows = await bank.list_questions(
        LeetCodeFilters(
            q=q,
            difficulty=difficulty,
            tag=tag,
            plan=plan,
            status=status,
            has_statement=has_statement,
            limit=limit,
            offset=offset,
        )
    )
    return LeetCodeListOut(
        total=total,
        items=[_summary(row) for row in rows],
        attribution=ATTRIBUTION,
    )


@router.get("/questions/{slug}", response_model=LeetCodeDetailOut)
async def get_question(
    slug: str,
    bank: LeetCodeBank = Depends(get_leetcode_bank),
) -> LeetCodeDetailOut:
    row = await bank.get_question(slug)
    if row is None:
        raise HTTPException(status_code=404, detail="question not found")
    summary = _summary(row)
    return LeetCodeDetailOut(
        **summary.model_dump(),
        statement_markdown=row.statement_markdown,
        example_testcases=row.example_testcases,
        fetched_at=row.fetched_at,
    )
