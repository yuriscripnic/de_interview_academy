import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from app.config import Settings
from app.shared.db.session import create_engine, init_db, session_factory
from app.shared.services import leetcode_sync
from app.shared.services.leetcode_bank import (
    LeetCodeBank,
    LeetCodeFilters,
    LeetCodeQuestionRow,
)
from app.shared.services.leetcode_fetch import (
    LeetCodeCatalogItem,
    LeetCodeFetchError,
    LeetCodeStatement,
)
from app.shared.services.leetcode_sync import sync


def make_item(
    slug: str,
    *,
    frontend_id: int | None = 1,
    paid_only: bool = False,
    user_status: str | None = "ac",
    study_plans: list[str] | None = None,
) -> LeetCodeCatalogItem:
    return LeetCodeCatalogItem(
        frontend_id=frontend_id,
        title=slug.replace("-", " ").title(),
        slug=slug,
        difficulty="Easy",
        tags=[{"name": "Database", "slug": "database"}],
        ac_rate=50.0,
        paid_only=paid_only,
        study_plans=study_plans or [],
        user_status=user_status,
    )


class FakeClient:
    def __init__(self, catalog, statements=None):
        self.catalog = catalog
        self.statements = statements or {}
        self.statement_calls: list[str] = []

    async def fetch_catalog(self):
        if isinstance(self.catalog, Exception):
            raise self.catalog
        return self.catalog

    async def fetch_statement(self, slug: str):
        self.statement_calls.append(slug)
        value = self.statements.get(slug)
        if isinstance(value, Exception):
            raise value
        return value

    async def aclose(self) -> None:
        pass


def make_settings(tmp_path, monkeypatch=None):
    secret = None
    if monkeypatch is not None:
        monkeypatch.setenv("LEETCODE_SESSION", "COOKIE-SUPER-SECRET")
        monkeypatch.setenv("LEETCODE_CSRF_TOKEN", "CSRF-SUPER-SECRET")
        secret = "COOKIE-SUPER-SECRET"
    settings = Settings(
        _env_file=None,
        leetcode_db_path=tmp_path / "db.sqlite",
        leetcode_data_dir=tmp_path / "raw_leetcode",
        tutor_provider="none",
    )
    return settings, secret


async def test_sync_counts_dump_and_rows_keep_failed_none(tmp_path, monkeypatch):
    settings, secret = make_settings(tmp_path, monkeypatch)
    catalog = [
        make_item("premium-one", frontend_id=1, paid_only=True),
        make_item("ok-problem", frontend_id=2),
        make_item("failing-problem", frontend_id=3),
    ]
    statements = {
        "ok-problem": LeetCodeStatement(markdown="# OK", example_testcases="ex"),
        "failing-problem": LeetCodeFetchError("boom"),
        "premium-one": LeetCodeStatement(markdown="should not fetch", example_testcases=None),
    }
    client = FakeClient(catalog, statements)
    summary = await sync(settings, client)
    assert summary.catalog_count == 3
    assert summary.statements_fetched == 1
    assert summary.statements_failed == 1
    assert summary.premium_skipped == 1
    assert summary.duration_s >= 0
    dump_path = Path(summary.raw_dump_path)
    assert dump_path == settings.leetcode_data_dir / "catalog.json"
    assert dump_path.is_file()
    raw_text = dump_path.read_text(encoding="utf-8")
    assert secret is not None and secret not in raw_text
    raw = json.loads(raw_text)
    assert len(raw["catalog"]) == 3
    assert set(raw["statements"]) == {"premium-one", "ok-problem", "failing-problem"}
    assert "premium-one" not in client.statement_calls

    engine = create_engine(settings.leetcode_db_path)
    bank = LeetCodeBank(session_factory(settings.leetcode_db_path, engine=engine))
    try:
        total, rows = await bank.list_questions(LeetCodeFilters(limit=10))
    finally:
        await engine.dispose()
    assert total == 3
    by_slug = {row.slug: row for row in rows}
    assert by_slug["ok-problem"].statement_markdown == "# OK"
    assert by_slug["ok-problem"].example_testcases == "ex"
    assert by_slug["premium-one"].statement_markdown is None
    assert by_slug["failing-problem"].statement_markdown is None
    assert by_slug["ok-problem"].difficulty == "easy"
    assert by_slug["ok-problem"].source_url == "https://leetcode.com/problems/ok-problem/"
    assert by_slug["ok-problem"].user_status == "ac"


async def test_rerunning_sync_is_idempotent(tmp_path):
    settings, _ = make_settings(tmp_path)
    client = FakeClient([make_item("a", frontend_id=1), make_item("b", frontend_id=2)])
    await sync(settings, client)
    client.statement_calls.clear()
    await sync(settings, client)
    engine = create_engine(settings.leetcode_db_path)
    bank = LeetCodeBank(session_factory(settings.leetcode_db_path, engine=engine))
    try:
        assert await bank.count() == 2
    finally:
        await engine.dispose()


async def test_catalog_only_skips_statement_fetches(tmp_path):
    settings, _ = make_settings(tmp_path)
    client = FakeClient([make_item("a"), make_item("p", paid_only=True)])
    summary = await sync(settings, client, fetch_statements=False)
    assert summary.statements_fetched == 0
    assert summary.statements_failed == 0
    assert client.statement_calls == []


async def test_catalog_failure_leaves_existing_rows_untouched(tmp_path):
    settings, _ = make_settings(tmp_path)
    engine = create_engine(settings.leetcode_db_path)
    await init_db(settings.leetcode_db_path, engine=engine)
    bank = LeetCodeBank(session_factory(settings.leetcode_db_path, engine=engine))
    await bank.upsert_many([
        LeetCodeQuestionRow(
            slug="existing",
            frontend_id=1,
            title="Existing",
            difficulty="easy",
            tags=[],
            ac_rate=None,
            paid_only=False,
            study_plans=[],
            statement_markdown="keep",
            example_testcases=None,
            user_status="ac",
            source_url="https://leetcode.com/problems/existing/",
            fetched_at=datetime(2026, 12, 28, tzinfo=UTC),
        )
    ])
    failing = FakeClient(LeetCodeFetchError("catalog failed"))
    with pytest.raises(LeetCodeFetchError):
        await sync(settings, failing)
    assert await bank.count() == 1
    row = await bank.get_question("existing")
    assert row is not None and row.statement_markdown == "keep"
    await engine.dispose()


def test_main_exits_1_on_fetch_error_without_leaking_cookie(tmp_path, monkeypatch, capsys):
    settings, secret = make_settings(tmp_path, monkeypatch)
    failing = FakeClient(LeetCodeFetchError("LeetCode request failed with HTTP 401"))
    monkeypatch.setattr(leetcode_sync, "Settings", lambda: settings)
    monkeypatch.setattr(
        leetcode_sync.LeetCodeClient,
        "from_settings",
        classmethod(lambda cls, s, **kwargs: failing),
    )
    monkeypatch.setattr("sys.argv", ["leetcode_sync", "--catalog-only"])
    with pytest.raises(SystemExit) as exc:
        leetcode_sync.main()
    assert exc.value.code == 1
    captured = capsys.readouterr()
    output = captured.out + captured.err
    assert "LEETCODE_SESSION" in output
    assert secret is not None and secret not in output
    assert "CSRF-SUPER-SECRET" not in output


def test_main_prints_summary_lines(tmp_path, monkeypatch, capsys):
    settings, _ = make_settings(tmp_path)
    client = FakeClient([make_item("ok")], {"ok": LeetCodeStatement("md", None)})

    async def fake_sync(s, c, *, fetch_statements=True):
        return leetcode_sync.SyncSummary(
            catalog_count=1,
            statements_fetched=1,
            statements_failed=0,
            premium_skipped=0,
            duration_s=0.5,
            raw_dump_path=str(tmp_path / "catalog.json"),
        )

    monkeypatch.setattr(leetcode_sync, "Settings", lambda: settings)
    monkeypatch.setattr(
        leetcode_sync.LeetCodeClient,
        "from_settings",
        classmethod(lambda cls, s, **kwargs: client),
    )
    monkeypatch.setattr(leetcode_sync, "sync", fake_sync)
    monkeypatch.setattr("sys.argv", ["leetcode_sync"])
    leetcode_sync.main()
    out = capsys.readouterr().out
    assert "catalog" in out.lower()
    assert "1" in out
