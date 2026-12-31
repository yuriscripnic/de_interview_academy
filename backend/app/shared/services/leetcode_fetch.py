"""LeetCode GraphQL client for the one-time personal LeetCode Bank fetch."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, replace
from typing import Any

import httpx

from app.config import Settings
from app.shared.services.html_markdown import html_to_markdown

PAGE_SIZE = 100
STUDY_PLAN_SLUGS = ("top-sql-50", "introduction-to-pandas")
# LeetCode exposes the database tag via filters.tags; pandas questions have empty
# topicTags and are listed under the "pandas" category (which also repeats the
# database rows; slug merge deduplicates them).
CATALOG_QUERIES = (
    {"categorySlug": "", "filters": {"tags": ["database"]}},
    {"categorySlug": "pandas", "filters": {}},
)

CATALOG_QUERY_UNAUTH = """
query problemsetQuestionList($categorySlug: String, $limit: Int, $skip: Int, $filters: QuestionListFilterInput) {
  problemsetQuestionList: questionList(
    categorySlug: $categorySlug
    limit: $limit
    skip: $skip
    filters: $filters
  ) {
    total: totalNum
    questions: data {
      acRate
      difficulty
      frontendQuestionId: questionFrontendId
      paidOnly: isPaidOnly
      title
      titleSlug
      topicTags { name slug }
    }
  }
}
"""

CATALOG_QUERY_AUTH = """
query problemsetQuestionList($categorySlug: String, $limit: Int, $skip: Int, $filters: QuestionListFilterInput) {
  problemsetQuestionList: questionList(
    categorySlug: $categorySlug
    limit: $limit
    skip: $skip
    filters: $filters
  ) {
    total: totalNum
    questions: data {
      acRate
      difficulty
      frontendQuestionId: questionFrontendId
      paidOnly: isPaidOnly
      status
      title
      titleSlug
      topicTags { name slug }
    }
  }
}
"""

STUDY_PLAN_QUERY = """
query studyPlanV2Detail($planSlug: String!) {
  studyPlanV2Detail(planSlug: $planSlug) {
    planSubGroups {
      questions { titleSlug }
    }
  }
}
"""

QUESTION_QUERY = """
query question($titleSlug: String!) {
  question(titleSlug: $titleSlug) {
    questionId
    title
    titleSlug
    content
    exampleTestcases
    isPaidOnly
  }
}
"""

DEFAULT_HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Referer": "https://leetcode.com/problemset/",
}

_sleep = asyncio.sleep


@dataclass(frozen=True)
class LeetCodeCatalogItem:
    frontend_id: int | None
    title: str
    slug: str
    difficulty: str
    tags: list[dict[str, str]]
    ac_rate: float | None
    paid_only: bool
    study_plans: list[str]
    user_status: str | None


@dataclass(frozen=True)
class LeetCodeStatement:
    markdown: str
    example_testcases: str | None


class LeetCodeFetchError(Exception):
    """Raised when LeetCode rejects or breaks a request."""


def _status_value(raw: object) -> str | None:
    if raw is None:
        return None
    value = str(raw).strip().lower()
    mapping = {
        "ac": "ac",
        "solved": "ac",
        "notac": "notac",
        "attempted": "notac",
        "todo": "todo",
    }
    return mapping.get(value)


def _frontend_id(raw: object) -> int | None:
    if isinstance(raw, bool):
        return None
    if isinstance(raw, int):
        return raw
    if isinstance(raw, str) and raw.strip().isdigit():
        return int(raw.strip())
    return None


class LeetCodeClient:
    def __init__(
        self,
        session_cookie: str | None = None,
        csrf_token: str | None = None,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
        base_url: str = "https://leetcode.com",
        delay_s: float = 0.3,
        max_retries: int = 3,
    ) -> None:
        self._session_cookie = session_cookie or None
        self._csrf_token = csrf_token or None
        self.base_url = base_url.rstrip("/")
        self.delay_s = delay_s
        self.max_retries = max_retries
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            transport=transport,
            timeout=httpx.Timeout(30.0),
        )
        self._request_count = 0

    @classmethod
    def from_settings(
        cls,
        settings: Settings,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> LeetCodeClient:
        session = (
            settings.leetcode_session.get_secret_value()
            if settings.leetcode_session is not None
            else None
        )
        csrf = (
            settings.leetcode_csrf_token.get_secret_value()
            if settings.leetcode_csrf_token is not None
            else None
        )
        return cls(
            session,
            csrf,
            transport=transport,
            delay_s=settings.leetcode_request_delay_s,
        )

    @property
    def authenticated(self) -> bool:
        return bool(self._session_cookie and self._csrf_token)

    def _sanitize(self, message: str) -> str:
        for secret in (self._session_cookie, self._csrf_token):
            if secret:
                message = message.replace(secret, "[redacted]")
        return message

    def _headers(self) -> dict[str, str]:
        headers = dict(DEFAULT_HEADERS)
        if self.authenticated:
            assert self._session_cookie is not None
            assert self._csrf_token is not None
            headers["Cookie"] = (
                f"LEETCODE_SESSION={self._session_cookie}; "
                f"csrftoken={self._csrf_token}"
            )
            headers["x-csrftoken"] = self._csrf_token
        return headers

    async def _graphql(
        self, query: str, variables: dict[str, Any]
    ) -> dict[str, Any]:
        headers = self._headers()
        if self._request_count > 0 and self.delay_s > 0:
            await _sleep(self.delay_s)
        self._request_count += 1
        attempt = 0
        while True:
            try:
                response = await self._client.post(
                    "/graphql",
                    json={"query": query, "variables": variables},
                    headers=headers,
                )
            except httpx.HTTPError as exc:
                if attempt < self.max_retries:
                    await _sleep(0.5 * (2 ** attempt))
                    attempt += 1
                    continue
                raise LeetCodeFetchError(
                    self._sanitize(f"LeetCode request failed: {type(exc).__name__}")
                ) from exc
            if response.status_code == 429 or response.status_code >= 500:
                if attempt < self.max_retries:
                    await _sleep(0.5 * (2 ** attempt))
                    attempt += 1
                    continue
                raise LeetCodeFetchError(
                    f"LeetCode request failed with HTTP {response.status_code}"
                )
            if response.status_code >= 400:
                raise LeetCodeFetchError(
                    f"LeetCode request failed with HTTP {response.status_code}"
                )
            try:
                payload = response.json()
            except ValueError as exc:
                raise LeetCodeFetchError("LeetCode returned invalid JSON") from exc
            errors = payload.get("errors") if isinstance(payload, dict) else None
            if errors:
                first = errors[0] if isinstance(errors, list) else errors
                message = (
                    first.get("message", "unknown error")
                    if isinstance(first, dict)
                    else str(first)
                )
                raise LeetCodeFetchError(
                    self._sanitize(f"LeetCode GraphQL error: {message}")
                )
            data = payload.get("data") if isinstance(payload, dict) else None
            return data if isinstance(data, dict) else {}

    def _parse_catalog_item(self, raw: dict[str, Any]) -> LeetCodeCatalogItem | None:
        slug = raw.get("titleSlug")
        title = raw.get("title")
        if not isinstance(slug, str) or not slug or not isinstance(title, str):
            return None
        tags = [
            {"name": str(tag.get("name", "")), "slug": str(tag.get("slug", ""))}
            for tag in (raw.get("topicTags") or [])
            if isinstance(tag, dict) and tag.get("slug")
        ]
        raw_id = raw.get("frontendQuestionId", raw.get("questionFrontendId"))
        raw_paid = raw.get("paidOnly", raw.get("isPaidOnly", False))
        raw_rate = raw.get("acRate")
        try:
            ac_rate = float(raw_rate) if raw_rate is not None else None
        except (TypeError, ValueError):
            ac_rate = None
        return LeetCodeCatalogItem(
            frontend_id=_frontend_id(raw_id),
            title=title,
            slug=slug,
            difficulty=str(raw.get("difficulty") or "").lower(),
            tags=tags,
            ac_rate=ac_rate,
            paid_only=bool(raw_paid),
            study_plans=[],
            user_status=(
                _status_value(raw.get("status"))
                if raw.get("status") is not None
                else ("todo" if self.authenticated else None)
            )
            if self.authenticated
            else None,
        )

    async def _fetch_study_plans(self) -> dict[str, list[str]]:
        membership: dict[str, list[str]] = {}
        for plan_slug in STUDY_PLAN_SLUGS:
            try:
                data = await self._graphql(
                    STUDY_PLAN_QUERY, {"planSlug": plan_slug}
                )
            except LeetCodeFetchError:
                continue
            detail = (
                data.get("studyPlanV2Detail")
                or data.get("studyPlanDetail")
                or {}
            )
            groups = detail.get("planSubGroups") or []
            for group in groups:
                if not isinstance(group, dict):
                    continue
                for question in group.get("questions") or []:
                    if not isinstance(question, dict):
                        continue
                    slug = question.get("titleSlug")
                    if isinstance(slug, str) and slug:
                        plans = membership.setdefault(slug, [])
                        if plan_slug not in plans:
                            plans.append(plan_slug)
        return membership

    async def fetch_catalog(self) -> list[LeetCodeCatalogItem]:
        query = CATALOG_QUERY_AUTH if self.authenticated else CATALOG_QUERY_UNAUTH
        merged: dict[str, LeetCodeCatalogItem] = {}
        for catalog_query in CATALOG_QUERIES:
            skip = 0
            while True:
                data = await self._graphql(
                    query,
                    {
                        "categorySlug": catalog_query["categorySlug"],
                        "skip": skip,
                        "limit": PAGE_SIZE,
                        "filters": catalog_query["filters"],
                    },
                )
                container = data.get("problemsetQuestionList") or {}
                questions = container.get("questions") or []
                total = container.get("total") or 0
                for raw in questions:
                    if not isinstance(raw, dict):
                        continue
                    item = self._parse_catalog_item(raw)
                    if item is None:
                        continue
                    existing = merged.get(item.slug)
                    if existing is None:
                        merged[item.slug] = item
                    else:
                        tags_by_slug = {
                            entry["slug"]: entry
                            for entry in [*existing.tags, *item.tags]
                        }
                        merged[item.slug] = replace(
                            existing,
                            tags=list(tags_by_slug.values()),
                            ac_rate=(
                                existing.ac_rate
                                if existing.ac_rate is not None
                                else item.ac_rate
                            ),
                            paid_only=existing.paid_only or item.paid_only,
                            user_status=existing.user_status or item.user_status,
                        )
                if not questions:
                    break
                skip += len(questions)
                try:
                    if skip >= int(total):
                        break
                except (TypeError, ValueError):
                    pass

        membership = await self._fetch_study_plans()
        items = [
            replace(item, study_plans=membership.get(slug, []))
            for slug, item in merged.items()
        ]
        items.sort(
            key=lambda item: (
                item.frontend_id is None,
                item.frontend_id if item.frontend_id is not None else 0,
                item.title,
            )
        )
        return items

    async def fetch_statement(self, slug: str) -> LeetCodeStatement | None:
        data = await self._graphql(QUESTION_QUERY, {"titleSlug": slug})
        question = data.get("question")
        if not isinstance(question, dict):
            return None
        if question.get("isPaidOnly") or question.get("paidOnly"):
            return None
        content = question.get("content")
        if not isinstance(content, str) or not content.strip():
            return None
        markdown = html_to_markdown(content)
        if not markdown:
            return None
        example = question.get("exampleTestcases")
        return LeetCodeStatement(
            markdown=markdown,
            example_testcases=(
                str(example) if example is not None and str(example).strip() else None
            ),
        )

    async def aclose(self) -> None:
        await self._client.aclose()
