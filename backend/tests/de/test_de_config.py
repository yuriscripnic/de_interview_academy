from app.config import Settings


def test_settings_use_ia_env_prefix_and_defaults(monkeypatch, tmp_path):
    monkeypatch.setenv("IA_DE_DB_PATH", str(tmp_path / "x.db"))
    settings = Settings(_env_file=None)
    assert settings.de_db_path == tmp_path / "x.db"
    assert settings.cors_origin == "http://localhost:5173"
    assert settings.pyspark_timeout_s == 120.0
    assert settings.sql_runner_timeout_s == 15.0


def test_leetcode_credentials_alias_secret_str_and_defaults(monkeypatch):
    monkeypatch.setenv("LEETCODE_SESSION", "session-secret-value")
    monkeypatch.setenv("LEETCODE_CSRF_TOKEN", "csrf-secret-value")
    monkeypatch.delenv("DE_LEETCODE_SESSION", raising=False)
    monkeypatch.delenv("DE_LEETCODE_CSRF_TOKEN", raising=False)
    settings = Settings(_env_file=None)
    assert settings.leetcode_session is not None
    assert settings.leetcode_session.get_secret_value() == "session-secret-value"
    assert "session-secret-value" not in str(settings.leetcode_session)
    assert settings.leetcode_csrf_token is not None
    assert settings.leetcode_csrf_token.get_secret_value() == "csrf-secret-value"
    assert "csrf-secret-value" not in str(settings.leetcode_csrf_token)
    assert settings.leetcode_request_delay_s == 0.3

    monkeypatch.delenv("LEETCODE_SESSION", raising=False)
    monkeypatch.delenv("LEETCODE_CSRF_TOKEN", raising=False)
    empty = Settings(_env_file=None)
    assert empty.leetcode_session is None
    assert empty.leetcode_csrf_token is None
