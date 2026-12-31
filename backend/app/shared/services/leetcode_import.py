"""Import a fetched LeetCode catalog dump into the local SQLite bank."""

from __future__ import annotations

import argparse
import asyncio
import json
from datetime import UTC, datetime
from pathlib import Path

from app.config import Settings
from app.shared.db.base import SharedBase
from app.shared.db.session import create_engine, init_db, session_factory
from app.shared.services.leetcode_bank import LeetCodeBank, LeetCodeQuestionRow


def _rows_from_dump(payload: dict, now: datetime) -> list[LeetCodeQuestionRow]:
    catalog = payload.get("catalog", [])
    statements = payload.get("statements", {})
    rows: list[LeetCodeQuestionRow] = []
    for item in catalog:
        if not isinstance(item, dict) or not item.get("slug"):
            continue
        slug = str(item["slug"])
        statement = statements.get(slug) if isinstance(statements, dict) else None
        if not isinstance(statement, dict):
            statement = None
        statement_markdown = (
            statement.get("markdown") if statement is not None else None
        )
        example_testcases = (
            statement.get("example_testcases") if statement is not None else None
        )
        rows.append(
            LeetCodeQuestionRow(
                slug=slug,
                frontend_id=item.get("frontend_id"),
                title=str(item.get("title", slug)),
                difficulty=str(item.get("difficulty", "easy")).lower(),
                tags=[
                    tag for tag in item.get("tags", []) if isinstance(tag, dict)
                ],
                ac_rate=item.get("ac_rate"),
                paid_only=bool(item.get("paid_only", False)),
                study_plans=[
                    plan
                    for plan in item.get("study_plans", [])
                    if isinstance(plan, str)
                ],
                statement_markdown=(
                    str(statement_markdown)
                    if statement_markdown is not None
                    else None
                ),
                example_testcases=(
                    str(example_testcases)
                    if example_testcases is not None
                    else None
                ),
                user_status=item.get("user_status"),
                source_url=(
                    f"https://leetcode.com/problems/{slug}/"
                ),
                fetched_at=now,
            )
        )
    return rows


async def import_catalog(
    settings: Settings, catalog_path: Path | None = None
) -> int:
    path = catalog_path or settings.leetcode_data_dir / "catalog.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = _rows_from_dump(payload, datetime.now(UTC))
    engine = create_engine(settings.leetcode_db_path)
    try:
        await init_db(settings.leetcode_db_path, engine=engine, base=SharedBase)
        bank = LeetCodeBank(session_factory(settings.leetcode_db_path, engine=engine))
        return await bank.upsert_many(rows)
    finally:
        await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Import the local LeetCode catalog dump into SQLite."
    )
    parser.add_argument(
        "--catalog",
        type=Path,
        default=None,
        help="Path to catalog.json (defaults to scrap_data/leetcode/catalog.json).",
    )
    args = parser.parse_args()
    settings = Settings()
    count = asyncio.run(import_catalog(settings, args.catalog))
    print(f"imported {count} LeetCode questions into {settings.leetcode_db_path}")


if __name__ == "__main__":
    main()
