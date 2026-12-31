from conftest import make_settings
from fastapi.testclient import TestClient

from app.main import create_app


def test_serves_built_frontend(tmp_path):
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "index.html").write_text("<html><body>DE Interview Academy</body></html>")
    app = create_app(make_settings(tmp_path, frontend_dist=dist))
    with TestClient(app) as client:
        response = client.get("/")
    assert response.status_code == 200
    assert "DE Interview Academy" in response.text
