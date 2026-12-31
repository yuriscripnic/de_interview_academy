from pathlib import Path

import pytest
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient

from app.config import Settings
from app.main import create_app

ROOT = Path(__file__).resolve().parents[3]
FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"


def make_settings(tmp_path: Path, **overrides) -> Settings:
    defaults = {
        "_env_file": None,
        "dsa_db_path": tmp_path / "dsa.sqlite",
        "de_db_path": tmp_path / "de.sqlite",
        "leetcode_db_path": tmp_path / "leetcode.sqlite",
        "leetcode_data_dir": tmp_path / "raw_leetcode",
        "dsa_content_dir": ROOT / "content" / "dsa",
        "de_content_dir": ROOT / "content" / "de",
        "timezone": "UTC",
        "tutor_provider": "none",
        "runner_timeout_s": 0.5,
    }
    defaults.update(overrides)
    return Settings(**defaults)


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
