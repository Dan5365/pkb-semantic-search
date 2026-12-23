"""Run the real API on a fixed split. Preserve raw rankings and per-query metrics."""
import argparse
import csv
import hashlib
import json
import math
import statistics
import time
from pathlib import Path
from urllib.request import Request, urlopen

from search_metrics.dataset_splitter import validate_splits
from search_metrics.dataset_validator import validate_dataset
from search_metrics.metrics import precision_at_k, recall_at_k, reciprocal_rank


def benchmark(folder, split, base_url):
    manifest = validate_dataset(folder)
    expected_version = hashlib.sha256((folder / "manifest.json").read_bytes()).hexdigest()
    dev, test = validate_splits(folder)
    queries = dev if split == "dev" else test
    relevant = {query: set() for query in queries}
    with (folder / "qrels.csv").open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            if row["query_id"] in relevant and row["relevance"] == "1":
                relevant[row["query_id"]].add(row["note_id"])
    trials = []
    for query, row in queries.items():
        for strategy in ("sparse", "dense", "hybrid"):
            request = Request(base_url + "/search", json.dumps(dict(query=row["query_text"], strategy=strategy, k=10)).encode(), {"Content-Type":"application/json"})
            start = time.perf_counter()
            with urlopen(request, timeout=120) as response:
                result = json.load(response)
            latency = (time.perf_counter() - start) * 1000
            if result["status"] != "ok" or result["effective_strategy"] != strategy:
                raise RuntimeError("Degraded retrieval cannot be scored")
            if result["corpus_version"] != expected_version:
                raise RuntimeError("The API corpus does not match the selected dataset")
            ranking = [item["note_id"] for item in result["results"]]
            truth = relevant[query]
            trials.append(dict(query_id=query, strategy=strategy, ranking=ranking, latency_ms=latency,
                corpus_version=result["corpus_version"], model=result["model"], index=result["index"],
                p5=precision_at_k(ranking, truth, 5), p10=precision_at_k(ranking, truth, 10),
                r5=recall_at_k(ranking, truth, 5), r10=recall_at_k(ranking, truth, 10), mrr10=reciprocal_rank(ranking, truth)))
    if any(len({trial[key] for trial in trials}) != 1 for key in ("corpus_version", "model", "index")):
        raise RuntimeError("Configuration drift")
    summary = {}
    for strategy in ("sparse", "dense", "hybrid"):
        rows = [trial for trial in trials if trial["strategy"] == strategy]
        latency = sorted(row["latency_ms"] for row in rows)
        summary[strategy] = {key: statistics.mean(row[key] for row in rows) for key in ("p5", "p10", "r5", "r10", "mrr10")}
        summary[strategy].update(median_ms=statistics.median(latency), p95_ms=latency[math.ceil(.95*len(latency))-1])
    return dict(dataset=manifest, manifest_sha256=expected_version, split=split, trials=trials, summary=summary)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, default=Path("datasets/synthetic_v1"))
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--url", default="http://localhost:8002")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = benchmark(args.dataset, args.split, args.url)
    with args.output.open("x", encoding="utf-8") as file:
        json.dump(result, file, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
