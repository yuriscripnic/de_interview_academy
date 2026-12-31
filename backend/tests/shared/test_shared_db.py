from datetime import UTC, datetime

from sqlalchemy import select

from app.shared.db.session import create_engine, init_db, session_factory
from app.shared.models import LeetCodeQuestion


async def test_leetcode_question_round_trip(tmp_path):
    db_path = tmp_path / "db.sqlite"
    engine = create_engine(db_path)
    await init_db(db_path, engine=engine)
    factory = session_factory(db_path, engine=engine)
    try:
        async with factory() as session:
            session.add(
                LeetCodeQuestion(
                    slug="combine-two-tables",
                    frontend_id=175,
                    title="Combine Two Tables",
                    difficulty="easy",
                    tags_json='[{"name": "Database", "slug": "database"}]',
                    ac_rate=76.4,
                    paid_only=False,
                    study_plans_json='["top-sql-50"]',
                    statement_markdown="Select names.",
                    example_testcases="Person = ...",
                    user_status="ac",
                    source_url="https://leetcode.com/problems/combine-two-tables/",
                    fetched_at=datetime(2026, 12, 28, tzinfo=UTC),
                )
            )
            await session.commit()
        async with factory() as session:
            row = (
                await session.execute(
                    select(LeetCodeQuestion).where(
                        LeetCodeQuestion.slug == "combine-two-tables"
                    )
                )
            ).scalar_one()
        assert row.frontend_id == 175
        assert row.title == "Combine Two Tables"
        assert row.difficulty == "easy"
        assert row.paid_only is False
        assert row.ac_rate == 76.4
        assert row.statement_markdown == "Select names."
        assert row.example_testcases == "Person = ..."
        assert row.user_status == "ac"
        assert row.study_plans_json == '["top-sql-50"]'
        assert row.source_url == "https://leetcode.com/problems/combine-two-tables/"
    finally:
        await engine.dispose()
