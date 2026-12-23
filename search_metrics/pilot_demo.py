import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Index the synthetic pilot and run real PostgreSQL retrieval")
    parser.add_argument("--dataset", type=Path, default=Path("datasets/synthetic_v1"))
    parser.add_argument("--index", action="store_true")
    args = parser.parse_args()
    from services.search import ingest, search
    from search_metrics.dataset_splitter import validate_splits
    import json

    if args.index:
        print(f"Indexed {ingest(args.dataset)} chunks")
    dev, _ = validate_splits(args.dataset)
    query = next(iter(dev.values()))["query_text"]
    print(json.dumps(search(query, ["sparse", "dense", "hybrid"], 5), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
