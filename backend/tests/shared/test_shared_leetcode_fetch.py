import json
from pathlib import Path

import httpx
import pytest

from app.config import Settings
from app.shared.services import leetcode_fetch
from app.shared.services.leetcode_fetch import (
    LeetCodeClient,
    LeetCodeFetchError,
    LeetCodeStatement,
)

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "leetcode"


def fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class Handler:
    def __init__(self):
        self.requests: list[tuple[httpx.Request, dict]] = []
        self.sleeps: list[float] = []
        self.responses: list[httpx.Response] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        self.requests.append((request, body))
        if self.responses:
            return self.responses.pop(0)
        query = body["query"]
        variables = body["variables"]
        if "problemsetQuestionList" in query:
            category = variables.get("categorySlug")
            skip = variables["skip"]
            if category == "pandas":
                return httpx.Response(200, json=fixture("catalog_pandas_page1.json"))
            return httpx.Response(
                200,
                json=fixture(
                    "catalog_database_page1.json"
                    if skip == 0
                    else "catalog_database_page2.json"
                ),
            )
        if "studyPlanV2Detail" in query:
            slug = variables["planSlug"]
            return httpx.Response(
                200,
                json=fixture(
                    "study_plan_top_sql.json"
                    if slug == "top-sql-50"
                    else "study_plan_pandas.json"
                ),
            )
        if "question(" in query:
            if variables["titleSlug"] == "premium-problem":
                return httpx.Response(200, json=fixture("question_premium.json"))
            return httpx.Response(
                200, json=fixture("question_combine_two_tables.json")
            )
        raise AssertionError(f"unexpected query: {query[:80]}")


delay_calls: list[float] = []


@pytest.fixture(autouse=True)
def reset_delays(monkeypatch):
    delay_calls.clear()

    async def record_sleep(delay: float) -> None:
        delay_calls.append(delay)

    monkeypatch.setattr(leetcode_fetch, "_sleep", record_sleep)


async def test_authenticated_requests_include_cookie_and_csrf_headers():
    handler = Handler()
    client = LeetCodeClient(
        session_cookie="abc123",
        csrf_token="tok456",
        transport=httpx.MockTransport(handler),
        delay_s=0,
    )
    assert client.authenticated is True
    items = await client.fetch_catalog()
    assert items
    catalog_requests = [
        (request, body)
        for request, body in handler.requests
        if "problemsetQuestionList" in body["query"]
    ]
    assert catalog_requests
    for request, body in catalog_requests:
        assert "LEETCODE_SESSION=abc123" in request.headers["cookie"]
        assert "csrftoken=tok456" in request.headers["cookie"]
        assert request.headers["x-csrftoken"] == "tok456"
        assert "status" in body["query"]
        assert "frontendQuestionId: questionFrontendId" in body["query"]
        assert "paidOnly: isPaidOnly" in body["query"]
    await client.aclose()


async def test_unauthenticated_requests_omit_headers_and_parse_catalog():
    handler = Handler()
    client = LeetCodeClient(
        transport=httpx.MockTransport(handler), delay_s=0
    )
    assert client.authenticated is False
    items = await client.fetch_catalog()
    assert {item.slug for item in items} == {
        "combine-two-tables",
        "second-highest-salary",
        "drop-missing-data",
    }
    for request, body in handler.requests:
        assert "cookie" not in {key.lower() for key in request.headers}
        assert "x-csrftoken" not in {key.lower() for key in request.headers}
        if "problemsetQuestionList" in body["query"]:
            assert "status" not in body["query"]
    assert all(item.user_status is None for item in items)
    await client.aclose()


async def test_pagination_merge_study_plans_and_ordering():
    handler = Handler()
    client = LeetCodeClient(
        session_cookie="s", csrf_token="c",
        transport=httpx.MockTransport(handler), delay_s=0,
    )
    items = await client.fetch_catalog()
    # Two pages for database (skip 0 then skip 1) and one page for pandas.
    catalog_calls = [
        (body["variables"]["categorySlug"], body["variables"]["skip"])
        for _, body in handler.requests
        if "problemsetQuestionList" in body["query"]
    ]
    assert ("", 0) in catalog_calls
    assert ("", 1) in catalog_calls
    assert ("pandas", 0) in catalog_calls
    by_slug = {item.slug: item for item in items}
    assert len(items) == 3
    combine = by_slug["combine-two-tables"]
    assert combine.frontend_id == 175
    assert combine.difficulty == "easy"
    assert combine.paid_only is False
    assert combine.user_status == "ac"
    assert [tag["slug"] for tag in combine.tags] == ["database", "pandas"]
    assert combine.study_plans == ["top-sql-50", "introduction-to-pandas"]
    assert by_slug["second-highest-salary"].study_plans == []
    assert by_slug["drop-missing-data"].study_plans == [
        "introduction-to-pandas"
    ]
    assert [item.frontend_id for item in items] == [175, 176, 2883]
    await client.aclose()


async def test_fetch_statement_returns_markdown_and_testcases():
    handler = Handler()
    client = LeetCodeClient(transport=httpx.MockTransport(handler), delay_s=0)
    statement = await client.fetch_statement("combine-two-tables")
    assert isinstance(statement, LeetCodeStatement)
    assert "Table: `Person`" in statement.markdown
    assert "```" in statement.markdown
    assert "- first" in statement.markdown
    assert "[problem](https://leetcode.com/problems/combine-two-tables/)" in statement.markdown
    assert statement.example_testcases == "Person table:\n+----------+----------+"
    await client.aclose()


async def test_fetch_statement_paid_only_returns_none():
    handler = Handler()
    client = LeetCodeClient(transport=httpx.MockTransport(handler), delay_s=0)
    assert await client.fetch_statement("premium-problem") is None
    await client.aclose()


async def test_graphql_errors_raise_sanitized_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"errors": [{"message": "boom"}]})

    client = LeetCodeClient(
        session_cookie="super-secret-cookie-value",
        csrf_token="super-secret-csrf-value",
        transport=httpx.MockTransport(handler),
        delay_s=0,
    )
    with pytest.raises(LeetCodeFetchError) as exc_info:
        await client.fetch_catalog()
    message = str(exc_info.value)
    assert "boom" in message
    assert "super-secret-cookie-value" not in message
    assert "super-secret-csrf-value" not in message
    await client.aclose()


async def test_http_429_retried_then_succeeds():
    handler = Handler()
    handler.responses = [
        httpx.Response(429, text="slow down"),
        httpx.Response(200, json=fixture("question_combine_two_tables.json")),
    ]
    client = LeetCodeClient(
        transport=httpx.MockTransport(handler), delay_s=0, max_retries=2
    )
    statement = await client.fetch_statement("combine-two-tables")
    assert statement is not None
    assert len(handler.requests) == 2
    assert delay_calls == [0.5]
    await client.aclose()


async def test_exhausted_retries_raise_fetch_error():
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(503, text="unavailable")

    client = LeetCodeClient(
        transport=httpx.MockTransport(handler), delay_s=0, max_retries=2
    )
    with pytest.raises(LeetCodeFetchError):
        await client.fetch_statement("combine-two-tables")
    assert calls["n"] == 3
    assert delay_calls == [0.5, 1.0]
    await client.aclose()


async def test_from_settings_reads_secret_values(monkeypatch):
    monkeypatch.setenv("LEETCODE_SESSION", "from-env-session")
    monkeypatch.setenv("LEETCODE_CSRF_TOKEN", "from-env-csrf")
    settings = Settings(_env_file=None, tutor_provider="none")
    seen: dict[str, str | None] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["cookie"] = request.headers.get("cookie")
        seen["csrf"] = request.headers.get("x-csrftoken")
        return httpx.Response(200, json={"data": {"question": None}})

    client = LeetCodeClient.from_settings(
        settings, transport=httpx.MockTransport(handler)
    )
    assert client.authenticated is True
    assert await client.fetch_statement("x") is None
    assert seen["cookie"] is not None
    assert "LEETCODE_SESSION=from-env-session" in seen["cookie"]
    assert "csrftoken=from-env-csrf" in seen["cookie"]
    assert seen["csrf"] == "from-env-csrf"
    await client.aclose()
