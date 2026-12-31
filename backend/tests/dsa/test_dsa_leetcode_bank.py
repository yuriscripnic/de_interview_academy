from datetime import UTC, datetime

import pytest

from app.shared.db.session import create_engine, init_db, session_factory
from app.shared.services.leetcode_bank import LeetCodeBank, LeetCodeFilters, LeetCodeQuestionRow


def make_row(
    slug: str,
    *,
    frontend_id: int | None = 1,
    title: str | None = None,
    difficulty: str = "easy",
    tags: list[dict[str, str]] | None = None,
    ac_rate: float | None = 50.0,
    paid_only: bool = False,
    study_plans: list[str] | None = None,
    statement_markdown: str | None = "statement",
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
        fetched_at=datetime(2026, 12, 28, tzinfo=UTC),
    )


@pytest.fixture
async def bank(tmp_path):
    db_path = tmp_path / "db.sqlite"
    engine = create_engine(db_path)
    await init_db(db_path, engine=engine)
    yield LeetCodeBank(session_factory(db_path, engine=engine))
    await engine.dispose()


async def test_upsert_is_idempotent_and_updates_fields(bank):
    first = make_row("combine-two-tables", frontend_id=175, title="Combine Two Tables")
    assert await bank.upsert_many([first]) == 1
    assert await bank.count() == 1
    updated = make_row(
        "combine-two-tables", frontend_id=175, title="Updated Title",
        difficulty="medium", ac_rate=12.5, user_status="todo",
        statement_markdown=None, paid_only=True,
    )
    assert await bank.upsert_many([updated]) == 1
    assert await bank.count() == 1
    row = await bank.get_question("combine-two-tables")
    assert row is not None
    assert row.title == "Updated Title"
    assert row.difficulty == "medium"
    assert row.ac_rate == 12.5
    assert row.user_status == "todo"
    assert row.statement_markdown is None
    assert row.paid_only is True
    assert await bank.get_question("missing") is None


async def test_list_filters(bank):
    await bank.upsert_many([
        make_row(
            "combine-two-tables", frontend_id=175, title="Combine Two Tables",
            difficulty="easy", tags=[{"name": "Database", "slug": "database"}],
            study_plans=["top-sql-50"], user_status="ac",
            statement_markdown="stmt",
        ),
        make_row(
            "drop-missing-data", frontend_id=2883, title="Drop Missing Data",
            difficulty="easy",
            tags=[{"name": "Pandas", "slug": "pandas"}],
            study_plans=["introduction-to-pandas"], user_status="notac",
            statement_markdown=None, paid_only=False,
        ),
        make_row(
            "second-highest-salary", frontend_id=176, title="Second Highest Salary",
            difficulty="medium", tags=[{"name": "Database", "slug": "database"}],
            study_plans=["top-sql-50"], user_status="todo",
            statement_markdown="stmt2", paid_only=True,
        ),
    ])

    total, items = await bank.list_questions(LeetCodeFilters())
    assert total == 3
    assert [row.slug for row in items] == [
        "combine-two-tables", "second-highest-salary", "drop-missing-data"
    ]

    total, items = await bank.list_questions(LeetCodeFilters(q="TABLES"))
    assert total == 1 and items[0].slug == "combine-two-tables"
    total, items = await bank.list_questions(LeetCodeFilters(q="pandas"))
    assert total == 0 or [r.slug for r in items] == []  # title has no capital Pandas

    total, items = await bank.list_questions(LeetCodeFilters(difficulty="medium"))
    assert total == 1 and items[0].slug == "second-highest-salary"
    total, items = await bank.list_questions(LeetCodeFilters(tag="pandas"))
    assert total == 1 and items[0].slug == "drop-missing-data"
    total, items = await bank.list_questions(LeetCodeFilters(plan="top-sql-50"))
    assert total == 2
    total, items = await bank.list_questions(LeetCodeFilters(status="ac"))
    assert total == 1 and items[0].slug == "combine-two-tables"
    total, items = await bank.list_questions(LeetCodeFilters(has_statement=True))
    assert total == 2
    total, items = await bank.list_questions(LeetCodeFilters(has_statement=False))
    assert total == 1 and items[0].slug == "drop-missing-data"


async def test_pagination_and_nulls_last_ordering(bank):
    await bank.upsert_many([
        make_row("b-problem", frontend_id=2, title="Beta"),
        make_row("null-problem", frontend_id=None, title="No Id"),
        make_row("a-problem", frontend_id=1, title="Alpha"),
        make_row("duplicate-id", frontend_id=2, title="Aardvark"),
        make_row("c-problem", frontend_id=3, title="Gamma"),
    ])
    total, items = await bank.list_questions(LeetCodeFilters(limit=2, offset=0))
    assert total == 5
    assert [row.slug for row in items] == ["a-problem", "duplicate-id"]
    total, items = await bank.list_questions(LeetCodeFilters(limit=2, offset=2))
    assert total == 5
    assert [row.slug for row in items] == ["b-problem", "c-problem"]
    total, items = await bank.list_questions(LeetCodeFilters(limit=10, offset=4))
    assert total == 5
    assert [row.slug for row in items] == ["null-problem"]
    total, items = await bank.list_questions(LeetCodeFilters(limit=5, offset=99))
    assert total == 5 and items == []
