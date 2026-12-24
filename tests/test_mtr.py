import os
import re

import pytest
from fastapi.testclient import TestClient
from psycopg.conninfo import conninfo_to_dict

from services.api import app
from services.search import chunk_text, connect, initialize, model


class WordTokenizer:
    def __call__(self, text, add_special_tokens=False, return_offsets_mapping=True):
        return {"offset_mapping": [match.span() for match in re.finditer(r"\S+", text)]}


def test_chunk_overlap():
    assert chunk_text("a b c d e f g", WordTokenizer(), 4, 1) == ["a b c d", "d e f g"]
    assert chunk_text("a b c d", WordTokenizer(), 4, 1) == ["a b c d"]
    with pytest.raises(ValueError):
        chunk_text("a", WordTokenizer(), 2, 2)


def test_chunks_keep_original_text():
    text = "Йога по вторникам, PostgreSQL  и ёлка"
    assert chunk_text(text, WordTokenizer(), 10, 2) == [text]
    assert chunk_text(text, WordTokenizer(), 3, 1) == ["Йога по вторникам,", "вторникам, PostgreSQL  и", "и ёлка"]


def test_note_input_validation():
    client = TestClient(app)
    assert client.post("/notes", json={"title":" ", "body":"text"}).status_code == 400
    assert client.put("/notes/x", json={"title":"x", "body":" ", "revision":0}).status_code == 400


@pytest.fixture
def real_db(monkeypatch):
    url = os.getenv("PKB_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set PKB_TEST_DATABASE_URL to a dedicated test database")
    if not conninfo_to_dict(url).get("dbname", "").endswith("_test"):
        pytest.fail("Integration tests require a database name ending in _test")
    monkeypatch.setenv("PKB_DATABASE_URL", url)
    initialize()
    with connect() as db:
        if db.execute("SELECT count(*) AS n FROM pkb_notes").fetchone()["n"]:
            pytest.fail("Integration database must be empty before tests")
    yield TestClient(app)
    with connect() as db:
        db.execute("DELETE FROM pkb_notes")
        db.execute("UPDATE pkb_corpus SET version='empty'")


def test_real_empty_database(real_db):
    response = real_db.post("/search", json={"query":"поиск", "strategy":"sparse"})
    assert response.status_code == 200
    assert response.json()["results"] == []
    assert real_db.get("/notes").json() == []


def test_real_end_to_end(real_db):
    client = real_db
    created = client.post("/notes", json={"title":"Индексы PostgreSQL", "body":"Для поиска в базе данных используется индекс PostgreSQL и полнотекстовый поиск."})
    assert created.status_code == 201, created.text
    note = created.json()
    identifier = note["note_id"]
    other = client.post("/notes", json={"title":"Кулинария", "body":"Рецепт овощного супа."})
    assert other.status_code == 201
    assert client.get("/health").json()["status"] == "ok"
    with connect() as db:
        assert db.execute("SELECT extversion FROM pg_extension WHERE extname='vector'").fetchone()
        vector = db.execute("SELECT vector_dims(embedding) AS dim FROM pkb_chunks WHERE note_id=%s", (identifier,)).fetchone()
        assert vector["dim"] == 384
    response = client.post("/search/compare", json={"query":"индексы PostgreSQL", "k":5})
    assert response.status_code == 200, response.text
    comparison = response.json()
    for strategy, result in comparison["strategies"].items():
        assert result["status"] == "ok"
        assert result["corpus_version"] == comparison["corpus_version"]
        ids = [row["note_id"] for row in result["results"]]
        assert identifier in ids and len(ids) == len(set(ids))
        single = client.post("/search", json={"query":"индексы PostgreSQL", "strategy":strategy, "k":5}).json()
        assert single["results"] == result["results"]
    assert comparison["strategies"]["sparse"]["results"][0]["note_id"] == identifier
    dense = comparison["strategies"]["dense"]["results"]
    assert next(row for row in dense if row["note_id"] == identifier)["excerpt"] == note["title"] + " " + note["body"]
    assert client.get(f"/notes/{identifier}").json()["body"] == note["body"]
    changed = client.put(f"/notes/{identifier}", json={"title":"Другая запись", "body":"Новый текст", "revision":1})
    assert changed.status_code == 200 and changed.json()["revision"] == 2
    assert client.put(f"/notes/{identifier}", json={"title":"x", "body":"x", "revision":1}).status_code == 409
    assert client.delete(f"/notes/{identifier}").status_code == 204
    assert client.get(f"/notes/{identifier}").status_code == 404
    with connect() as db:
        assert db.execute("SELECT count(*) AS n FROM pkb_chunks WHERE note_id=%s", (identifier,)).fetchone()["n"] == 0


def test_embedding_failure_fallback(real_db, monkeypatch):
    client = real_db
    note = client.post("/notes", json={"title":"Поиск", "body":"Поиск заметок"}).json()
    def unavailable(*args):
        raise RuntimeError("injected model outage")
    monkeypatch.setattr("services.search.embed", unavailable)
    response = client.post("/search/compare", json={"query":"поиск", "k":5}).json()
    assert response["strategies"]["dense"]["status"] == "degraded"
    assert response["strategies"]["sparse"]["status"] == "ok"
    assert response["strategies"]["hybrid"]["effective_strategy"] == "sparse"
    monkeypatch.setattr("services.notes.note_chunks", unavailable)
    revision = note["revision"]
    assert client.put(f'/notes/{note["note_id"]}', json={"title":"changed","body":"changed","revision":revision}).status_code == 503
    assert client.get(f'/notes/{note["note_id"]}').json()["revision"] == revision


def test_cached_model_without_external_network(monkeypatch):
    if not os.getenv("PKB_TEST_DATABASE_URL"):
        pytest.skip("Run with integration configuration and downloaded local model")
    import socket
    from services.search import embed

    original_connect = socket.socket.connect
    def local_only(sock, address):
        if isinstance(address, tuple) and address[0] not in {"127.0.0.1", "::1"}:
            raise OSError("External socket blocked for offline integration test")
        return original_connect(sock, address)

    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    monkeypatch.setattr(socket.socket, "connect", local_only)
    model.cache_clear()
    assert len(__import__('json').loads(embed("локальный поиск"))) == 384
