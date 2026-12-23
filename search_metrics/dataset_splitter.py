"""Validate frozen splits, preserving the original dataset and labels."""
import csv
from pathlib import Path


def read_queries(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    if not rows or any(not row.get("query_id") or not row.get("query_text") or not row.get("family_id") for row in rows):
        raise ValueError(f"Missing query metadata in {path}")
    by_id = {row["query_id"]: row for row in rows}
    if len(by_id) != len(rows):
        raise ValueError(f"Duplicate query ID in {path}")
    return by_id


def validate_splits(folder):
    folder = Path(folder)
    all_queries = read_queries(folder / "queries.csv")
    dev = read_queries(folder / "splits/dev_queries.csv")
    test = read_queries(folder / "splits/test_queries.csv")
    if dev.keys() & test.keys() or dev | test != all_queries:
        raise ValueError("Split IDs overlap or do not match the corpus")
    for field in ("family_id", "query_text"):
        if {row[field].strip().casefold() for row in dev.values()} & {row[field].strip().casefold() for row in test.values()}:
            raise ValueError(f"Split leakage: {field}")
    return dev, test
