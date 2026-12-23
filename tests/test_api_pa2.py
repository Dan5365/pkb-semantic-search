import pytest

pytest.importorskip("fastapi")
pytest.importorskip("psycopg")

from fastapi.testclient import TestClient
from services.api import app


def test_api_validation():
    client = TestClient(app)
    for payload in ({"query":" ", "strategy":"dense"}, {"query":"q", "strategy":"wrong"}, {"query":"q", "strategy":"sparse", "k":0}):
        assert client.post("/search", json=payload).status_code == 400


def test_search_dispatch(monkeypatch):
    def fixture(query, strategies, k):
        return {strategy: {"corpus_version":"fixture", "strategy":strategy, "k":k} for strategy in strategies}
    monkeypatch.setattr("services.api.search", fixture)
    client = TestClient(app)
    assert client.post("/search", json={"query":"q", "strategy":"dense", "k":3}).json()["strategy"] == "dense"
    response = client.post("/search/compare", json={"query":"q", "k":3}).json()
    assert set(response["strategies"]) == {"sparse", "dense", "hybrid"}


def test_database_failure(monkeypatch):
    import psycopg

    def unavailable(*args):
        raise psycopg.OperationalError("fixture outage")

    monkeypatch.setattr("services.api.search", unavailable)
    monkeypatch.setattr("services.api.connect", unavailable)
    client = TestClient(app)
    assert client.get("/health").status_code == 503
    assert client.post("/search", json={"query":"q", "strategy":"sparse"}).status_code == 503
