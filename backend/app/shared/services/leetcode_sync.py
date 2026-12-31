"""One-time LeetCode catalog/statement sync into SQLite and raw JSON dump."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import time
from dataclasses import asdict, dataclass
from datetime import UTC, datetime

from app.config import Settings
from app.shared.db.base import SharedBase
from app.shared.db.session import init_db, session_factory
from app.shared.services.leetcode_bank import LeetCodeBank, LeetCodeQuestionRow
from app.shared.services.leetcode_fetch import (
    LeetCodeClient,
    LeetCodeFetchError,
    LeetCodeStatement,
)


@dataclass(frozen=True)
class SyncSummary:
    catalog_count: int
    statements_fetched: int
    statements_failed: int
    premium_skipped: int
    duration_s: float
    raw_dump_path: str


async def sync(
    settings: Settings,
    client: LeetCodeClient | None = None,
    *,
    fetch_statements: bool = True,
) -> SyncSummary:
    started = time.perf_counter()
    await init_db(settings.leetcode_db_path, base=SharedBase)
    owned_client = client is None
    if client is None:
        client = LeetCodeClient.from_settings(settings)
    try:
        catalog = await client.fetch_catalog()
        statements: dict[str, LeetCodeStatement | None] = {}
        statements_fetched = 0
        statements_failed = 0
        premium_skipped = 0
        if fetch_statements:
            for item in catalog:
                if item.paid_only:
                    premium_skipped += 1
                    statements[item.slug] = None
                    continue
                try:
                    statement = await client.fetch_statement(item.slug)
                except LeetCodeFetchError:
                    statements_failed += 1
                    statements[item.slug] = None
                    continue
                if statement is None:
                    premium_skipped += 1
                    statements[item.slug] = None
                else:
                    statements_fetched += 1
                    statements[item.slug] = statement
        else:
            premium_skipped = sum(1 for item in catalog if item.paid_only)

        data_dir = settings.leetcode_data_dir
        data_dir.mkdir(parents=True, exist_ok=True)
        dump_path = data_dir / "catalog.json"
        dump_payload = {
            "catalog": [asdict(item) for item in catalog],
            "statements": {
                slug: asdict(statement) if statement is not None else None
                for slug, statement in statements.items()
            },
        }
        dump_path.write_text(
            json.dumps(dump_payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        now = datetime.now(UTC)
        rows: list[LeetCodeQuestionRow] = []
        for item in catalog:
            statement = statements.get(item.slug)
            rows.append(
                LeetCodeQuestionRow(
                    slug=item.slug,
                    frontend_id=item.frontend_id,
                    title=item.title,
                    difficulty=item.difficulty.lower(),
                    tags=item.tags,
                    ac_rate=item.ac_rate,
                    paid_only=item.paid_only,
                    study_plans=item.study_plans,
                    statement_markdown=(
                        statement.markdown if statement is not None else None
                    ),
                    example_testcases=(
                        statement.example_testcases
                        if statement is not None
                        else None
                    ),
                    user_status=item.user_status,
                    source_url=f"https://leetcode.com/problems/{item.slug}/",
                    fetched_at=now,
                )
            )
        bank = LeetCodeBank(session_factory(settings.leetcode_db_path))
        await bank.upsert_many(rows)
        return SyncSummary(
            catalog_count=len(catalog),
            statements_fetched=statements_fetched,
            statements_failed=statements_failed,
            premium_skipped=premium_skipped,
            duration_s=time.perf_counter() - started,
            raw_dump_path=str(dump_path),
        )
    finally:
        if owned_client:
            await client.aclose()


async def _run_main(settings: Settings, *, fetch_statements: bool) -> SyncSummary:
    client = LeetCodeClient.from_settings(settings)
    try:
        return await sync(settings, client, fetch_statements=fetch_statements)
    finally:
        await client.aclose()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fetch LeetCode database/pandas questions into the local bank."
    )
    parser.add_argument(
        "--catalog-only",
        action="store_true",
        help="Fetch catalog metadata without question statements.",
    )
    args = parser.parse_args()
    settings = Settings()
    try:
        summary = asyncio.run(
            _run_main(settings, fetch_statements=not args.catalog_only)
        )
    except LeetCodeFetchError as exc:
        print(f"LeetCode fetch failed: {exc}", file=sys.stderr)
        print(
            "Hint: check LEETCODE_SESSION and LEETCODE_CSRF_TOKEN in "
            "de_interview_academy/.env (never commit real cookies), then run "
            "`make fetch-leetcode` again.",
            file=sys.stderr,
        )
        raise SystemExit(1) from exc
    print(f"catalog: {summary.catalog_count} questions")
    print(f"statements fetched: {summary.statements_fetched}")
    print(f"statements failed: {summary.statements_failed}")
    print(f"premium skipped: {summary.premium_skipped}")
    print(f"raw dump: {summary.raw_dump_path}")
    print(f"duration: {summary.duration_s:.1f}s")


if __name__ == "__main__":
    main()
