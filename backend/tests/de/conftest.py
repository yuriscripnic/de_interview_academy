from pathlib import Path

import pytest
from asgi_lifespan import LifespanManager
from content_fixtures import write_fixture_content
from httpx import ASGITransport, AsyncClient

from app.config import Settings
from app.main import create_app

ROOT = Path(__file__).resolve().parents[3]
real_content_dir = ROOT / "content" / "de"


def make_settings(tmp_path: Path, content_dir: Path | None = None) -> Settings:
    de_content = content_dir or (tmp_path / "content")
    if content_dir is None:
        write_fixture_content(de_content)
    return Settings(
        _env_file=None,
        dsa_db_path=tmp_path / "dsa.sqlite",
        de_db_path=tmp_path / "de.sqlite",
        leetcode_db_path=tmp_path / "leetcode.sqlite",
        dsa_content_dir=ROOT / "content" / "dsa",
        de_content_dir=de_content,
        timezone="UTC",
        tutor_provider="none",
        runner_timeout_s=0.5,
    )


@pytest.fixture
async def app(tmp_path):
    app = create_app(make_settings(tmp_path))
    async with LifespanManager(app):
        yield app


@pytest.fixture
async def client(app):
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        yield client
