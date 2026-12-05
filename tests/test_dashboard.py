from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import demo
from app.config import settings
from app.db import get_db
from app.main import app


def test_demo_serves_dashboard_and_combines_real_filters(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path / 'demo.db'}")
    session_factory = sessionmaker(bind=engine)
    monkeypatch.setattr(settings, "app_env", "demo")
    monkeypatch.setattr(demo, "engine", engine)
    monkeypatch.setattr(demo, "SessionLocal", session_factory)

    def demo_db():
        with session_factory() as session:
            yield session

    monkeypatch.setitem(app.dependency_overrides, get_db, demo_db)
    with TestClient(app) as client:
        assert "Find issues that need a response." in client.get("/").text
        assert client.get("/dashboard-mode").json() == {"sample": True}
        repo = client.get("/repos").json()[0]
        assert repo["name"] == "release-tracker"
        endpoint = f"/repos/{repo['id']}/issues"
        assert len(client.get(endpoint).json()) == 6
        filtered = client.get(endpoint, params={"unanswered": True, "stale_days": 7, "label": "bug"})
        assert [row["number"] for row in filtered.json()] == [31, 12]
        assert client.get(endpoint, params={"label": "%"}).json() == []
        assert client.get(endpoint, params={"stale_days": -1}).status_code == 422
        assert client.post("/repos", json={"owner": "other", "name": "repo"}).status_code == 403
        assert client.post(f"/repos/{repo['id']}/sync").status_code == 403
    engine.dispose()
