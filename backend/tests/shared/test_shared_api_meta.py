from asgi_lifespan import LifespanManager
from conftest import make_settings
from httpx import ASGITransport, AsyncClient

from app.main import create_app


async def test_health(client):
    response = await client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "0.1.0"}


async def test_meta_reports_tutor_disabled_when_provider_none(client):
    response = await client.get("/api/meta")
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {
        "app_version",
        "tutor_enabled",
        "tutor_provider",
        "tutor_model",
    }
    assert body["tutor_enabled"] is False
    assert body["tutor_provider"] == "none"
    assert body["app_version"] == "0.1.0"
    lowered = response.text.lower()
    assert "api_key" not in lowered
    assert "secret" not in lowered


async def test_config_alias_matches_meta(client):
    config = (await client.get("/api/config")).json()
    meta = (await client.get("/api/meta")).json()
    assert config == meta
    assert config["tutor_enabled"] is False
    assert config["tutor_model"] == "claude-opus-5-5"


async def test_config_reports_openai_when_configured(tmp_path):
    app = create_app(
        make_settings(
            tmp_path,
            tutor_provider="openai",
            openai_api_key="key",
        )
    )
    async with LifespanManager(app), AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        body = (await client.get("/api/config")).json()
        meta = (await client.get("/api/meta")).json()
        assert meta == body
    assert body["tutor_enabled"] is True
    assert body["tutor_provider"] == "openai"
    assert body["tutor_model"] == "deepseek-v4.1-flash"
