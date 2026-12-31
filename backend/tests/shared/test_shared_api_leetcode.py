import json
from datetime import UTC, datetime

from asgi_lifespan import LifespanManager
from conftest import make_settings
from httpx import ASGITransport, AsyncClient

from app.config import Settings
from app.main import create_app
from app.shared.services.leetcode_bank import LeetCodeBank, LeetCodeQuestionRow
from app.shared.services.leetcode_import import import_catalog

ATTRIBUTION = "Fetched from LeetCode for personal study use; not original content."


def row(
    slug: str,
    *,
    frontend_id: int | None = 1,
    title: str | None = None,
    difficulty: str = "easy",
    tags: list[dict[str, str]] | None = None,
    ac_rate: float | None = 50.0,
    paid_only: bool = False,
    study_plans: list[str] | None = None,
    statement_markdown: str | None = "Fetched statement",
    example_testcases: str | None = "examples",
    user_status: str | None = "ac",
) -> LeetCodeQuestionRow:
    return LeetCodeQuestionRow(
        slug=slug,
        frontend_id=frontend_id,
        title=title or slug.replace("-", " ").title(),
        difficulty=difficulty,
        tags=tags if tags is not None else [{"name": "Database", "slug": "database"}],
        ac_rate=ac_rate,
        paid_only=paid_only,
        study_plans=study_plans or [],
        statement_markdown=statement_markdown,
        example_testcases=example_testcases,
        user_status=user_status,
        source_url=f"https://leetcode.com/problems/{slug}/",
        fetched_at=datetime(2026, 12, 28, 10, 0, tzinfo=UTC),
    )


async def seed(app, rows):
    await LeetCodeBank(app.state.shared_session_factory).upsert_many(rows)


async def test_empty_bank_returns_total_zero(client):
    response = await client.get("/api/leetcode/questions")
    assert response.status_code == 200
    assert response.json() == {
        "total": 0,
        "items": [],
        "attribution": ATTRIBUTION,
    }


async def test_list_filters_pagination_and_detail(client, app):
    await seed(
        app,
        [
            row(
                "combine-two-tables", frontend_id=175, title="Combine Two Tables",
                difficulty="easy", tags=[{"name": "Database", "slug": "database"}],
                study_plans=["top-sql-50"], user_status="ac",
                statement_markdown="Select names.", example_testcases="Person table",
            ),
            row(
                "drop-missing-data", frontend_id=2883, title="Drop Missing Data",
                difficulty="easy", tags=[{"name": "Pandas", "slug": "pandas"}],
                study_plans=["introduction-to-pandas"], user_status="notac",
                statement_markdown=None, example_testcases=None,
            ),
            row(
                "second-highest-salary", frontend_id=176, title="Second Highest Salary",
                difficulty="medium", tags=[{"name": "Database", "slug": "database"}],
                study_plans=["top-sql-50"], user_status="todo", paid_only=True,
                statement_markdown=None, example_testcases=None,
            ),
        ],
    )
    body = (await client.get("/api/leetcode/questions")).json()
    assert body["total"] == 3
    assert body["attribution"] == ATTRIBUTION
    assert [item["slug"] for item in body["items"]] == [
        "combine-two-tables", "second-highest-salary", "drop-missing-data"
    ]
    first = body["items"][0]
    assert first == {
        "slug": "combine-two-tables",
        "frontend_id": 175,
        "title": "Combine Two Tables",
        "difficulty": "easy",
        "tags": [{"name": "Database", "slug": "database"}],
        "ac_rate": 50.0,
        "paid_only": False,
        "study_plans": ["top-sql-50"],
        "user_status": "ac",
        "has_statement": True,
        "source_url": "https://leetcode.com/problems/combine-two-tables/",
    }

    queries = {
        "q=tables": ["combine-two-tables"],
        "difficulty=medium": ["second-highest-salary"],
        "tag=pandas": ["drop-missing-data"],
        "plan=top-sql-50": ["combine-two-tables", "second-highest-salary"],
        "status=ac": ["combine-two-tables"],
        "has_statement=true": ["combine-two-tables"],
        "has_statement=false": ["second-highest-salary", "drop-missing-data"],
    }
    for query, slugs in queries.items():
        response = await client.get(f"/api/leetcode/questions?{query}")
        assert response.status_code == 200, response.text
        payload = response.json()
        assert [item["slug"] for item in payload["items"]] == slugs, query
        assert payload["total"] == len(slugs), query

    paged = (await client.get("/api/leetcode/questions?limit=2&offset=1")).json()
    assert paged["total"] == 3
    assert [item["slug"] for item in paged["items"]] == [
        "second-highest-salary", "drop-missing-data"
    ]
    assert (await client.get("/api/leetcode/questions?limit=201")).status_code == 422
    assert (await client.get("/api/leetcode/questions?offset=-1")).status_code == 422

    detail = (await client.get("/api/leetcode/questions/combine-two-tables")).json()
    assert detail["slug"] == "combine-two-tables"
    assert detail["statement_markdown"] == "Select names."
    assert detail["example_testcases"] == "Person table"
    assert detail["has_statement"] is True
    assert detail["fetched_at"].startswith("2026-12-28T10:00:00")
    assert detail["source_url"] == "https://leetcode.com/problems/combine-two-tables/"

    paid_only = (
        await client.get("/api/leetcode/questions/second-highest-salary")
    ).json()
    assert paid_only["paid_only"] is True
    assert paid_only["has_statement"] is False
    assert paid_only["statement_markdown"] is None
    assert paid_only["example_testcases"] is None

    assert (await client.get("/api/leetcode/questions/nope")).status_code == 404


async def test_import_catalog_dump(tmp_path):
    catalog_path = tmp_path / "catalog.json"
    catalog_path.write_text(
        json.dumps(
            {
                "catalog": [
                    {
                        "frontend_id": 175,
                        "title": "Combine Two Tables",
                        "slug": "combine-two-tables",
                        "difficulty": "Easy",
                        "tags": [{"name": "Database", "slug": "database"}],
                        "ac_rate": 80.2,
                        "paid_only": False,
                        "study_plans": ["top-sql-50"],
                        "user_status": "todo",
                    }
                ],
                "statements": {
                    "combine-two-tables": {
                        "markdown": "Select columns.",
                        "example_testcases": "Person table",
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    settings = Settings(
        _env_file=None,
        dsa_db_path=tmp_path / "dsa.sqlite",
        de_db_path=tmp_path / "de.sqlite",
        leetcode_db_path=tmp_path / "leetcode.sqlite",
        leetcode_data_dir=tmp_path,
    )
    assert await import_catalog(settings, catalog_path) == 1
    from app.shared.db.session import create_engine, session_factory

    engine = create_engine(settings.leetcode_db_path)
    try:
        bank = LeetCodeBank(session_factory(settings.leetcode_db_path, engine=engine))
        row = await bank.get_question("combine-two-tables")
    finally:
        await engine.dispose()
    assert row is not None
    assert row.difficulty == "easy"
    assert row.statement_markdown == "Select columns."
    assert row.study_plans == ["top-sql-50"]


async def test_responses_never_include_cookie_value(tmp_path, monkeypatch):
    secret = "LEETCODE-SESSION-SECRET-VALUE"
    csrf = "LEETCODE-CSRF-SECRET-VALUE"
    monkeypatch.setenv("LEETCODE_SESSION", secret)
    monkeypatch.setenv("LEETCODE_CSRF_TOKEN", csrf)
    app = create_app(make_settings(tmp_path))
    async with LifespanManager(app), AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        assert app.state.settings.leetcode_session is not None
        assert app.state.settings.leetcode_session.get_secret_value() == secret
        await seed(app, [row("combine-two-tables", frontend_id=175)])
        for path in (
            "/api/leetcode/questions",
            "/api/leetcode/questions/combine-two-tables",
        ):
            response = await client.get(path)
            assert response.status_code == 200
            assert secret not in response.text
            assert csrf not in response.text
