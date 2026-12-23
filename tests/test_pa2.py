import pytest
from pathlib import Path

from search_metrics.dataset_validator import validate_dataset
from search_metrics.metrics import precision_at_k, recall_at_k, reciprocal_rank, mrr_at_k
from services.retrieval import rrf


def test_metrics():
    ranking = ["a", "a", "b", "c"]
    relevant = {"b", "c", "d"}
    assert precision_at_k(ranking, relevant, 5) == 2 / 5
    assert recall_at_k(ranking, relevant, 5) == 2 / 3
    assert reciprocal_rank(ranking, relevant) == 1 / 2
    assert mrr_at_k([ranking, []], [relevant, relevant]) == 1 / 4


def test_empty_and_invalid_k():
    assert precision_at_k([], {"a"}, 5) == 0
    assert recall_at_k([], set(), 5) == 0
    assert reciprocal_rank([], {"a"}) == 0
    with pytest.raises(ValueError):
        precision_at_k([], [], 0)


def test_rrf_ties_and_duplicates():
    a, b = {"note_id": "a"}, {"note_id": "b"}
    result = rrf([b, b, a], [a, b])
    assert [row["note_id"] for row in result] == ["a", "b"]
    assert result[0]["score"] == pytest.approx(1 / 61 + 1 / 62)


def test_synthetic_dataset():
    report = validate_dataset(Path("datasets/synthetic_v1"))
    assert (report["notes"], report["queries"], report["pairs"]) == (120, 60, 7200)
    assert (report["dev"], report["test"]) == (20, 40)
    assert report["label_status"] == "provisional"


def test_split_leakage(tmp_path):
    from search_metrics.dataset_splitter import validate_splits
    header = "query_id,query_text,family_id\n"
    first = "Q1,one,F1\n"
    second = "Q2,two,F1\n"
    (tmp_path / "splits").mkdir()
    (tmp_path / "queries.csv").write_text(header + first + second)
    (tmp_path / "splits/dev_queries.csv").write_text(header + first)
    (tmp_path / "splits/test_queries.csv").write_text(header + second)
    with pytest.raises(ValueError, match="leakage"):
        validate_splits(tmp_path)


def test_missing_label_is_rejected(tmp_path):
    import hashlib
    import json

    (tmp_path / "splits").mkdir()
    header = "query_id,query_text,family_id\n"
    first, second = "Q1,one,F1\n", "Q2,two,F2\n"
    (tmp_path / "queries.csv").write_text(header + first + second)
    (tmp_path / "splits/dev_queries.csv").write_text(header + first)
    (tmp_path / "splits/test_queries.csv").write_text(header + second)
    (tmp_path / "notes.jsonl").write_text('{"note_id":"N1","text":"example"}\n')
    (tmp_path / "qrels.csv").write_text("query_id,note_id,relevance\nQ1,N1,1\n")
    hashes = {p.relative_to(tmp_path).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in tmp_path.rglob("*") if p.is_file()}
    (tmp_path / "manifest.json").write_text(json.dumps({"sha256": hashes}))
    with pytest.raises(ValueError, match="Missing labels"):
        validate_dataset(tmp_path)
