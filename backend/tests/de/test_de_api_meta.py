async def test_meta_reports_tutor_disabled_when_provider_none(client):
    response = await client.get("/api/meta")
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"app_version", "tutor_enabled", "tutor_provider", "tutor_model"}
    assert body["tutor_enabled"] is False
    assert body["tutor_provider"] == "none"
    assert body["app_version"] == "0.1.0"
    lowered = response.text.lower()
    assert "api_key" not in lowered
    assert "secret" not in lowered
