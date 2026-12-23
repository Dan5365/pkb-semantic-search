import argparse
import csv
import hashlib
import json
from pathlib import Path


def load_notes(path: Path) -> list[dict]:
    notes = []
    first_line_by_id = {}

    with path.open(encoding="utf-8-sig") as file:
        for line_number, line in enumerate(file, start=1):
            location = f"{path}, строка {line_number}"

            try:
                note = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"{location}: некорректный JSON ({error.msg})."
                ) from error

            if not isinstance(note, dict):
                raise ValueError(f"{location}: ожидался JSON-объект.")

            note_id = note.get("note_id")
            if not isinstance(note_id, str) or not note_id.strip():
                raise ValueError(f"{location}: note_id должен быть непустой строкой.")

            text = note.get("text")
            if not isinstance(text, str) or not text.strip():
                raise ValueError(f"{location}: text должен быть непустой строкой.")

            note_id = note_id.strip()
            if note_id in first_line_by_id:
                first_line = first_line_by_id[note_id]
                raise ValueError(
                    f"{location}: повторяющийся ID {note_id!r}. "
                    f"Первое появление — строка {first_line}."
                )

            first_line_by_id[note_id] = line_number
            note["note_id"] = note_id
            notes.append(note)

    if not notes:
        raise ValueError(f"{path}: файл не содержит заметок.")

    return notes


def main() -> int:
    parser = argparse.ArgumentParser(description="Проверяет файл заметок JSONL.")
    parser.add_argument(
        "path",
        type=Path,
        nargs="?",
        default=Path("private_data/notes.jsonl"),
    )
    args = parser.parse_args()

    try:
        if args.path.is_dir():
            print(json.dumps(validate_dataset(args.path), indent=2))
            return 0
        notes = load_notes(args.path)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")

    print(f"Проверка пройдена. Заметок: {len(notes)}")
    return 0


def validate_dataset(folder: Path) -> dict:
    from search_metrics.dataset_splitter import validate_splits

    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    for name, expected in manifest["sha256"].items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"SHA-256 mismatch: {name}")
    notes = {note["note_id"] for note in load_notes(folder / "notes.jsonl")}
    dev, test = validate_splits(folder)
    queries = dev | test
    pairs = set()
    relevant = {query: set() for query in queries}
    with (folder / "qrels.csv").open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            query, note, label = row["query_id"], row["note_id"], row["relevance"]
            if query not in queries or note not in notes or label not in {"0", "1"} or (query, note) in pairs:
                raise ValueError(f"Invalid or duplicate qrel: {query}, {note}")
            pairs.add((query, note))
            if label == "1":
                relevant[query].add(note)
    if len(pairs) != len(notes) * len(queries) or not all(relevant.values()):
        raise ValueError("Missing labels or query without relevant notes")
    counts = dict(notes=len(notes), queries=len(queries), dev=len(dev), test=len(test), pairs=len(pairs), positives=sum(map(len, relevant.values())))
    counts["negatives"] = counts["pairs"] - counts["positives"]
    if any(manifest[key] != value for key, value in counts.items()):
        raise ValueError("Manifest counts do not match dataset")
    return counts | {"label_status": manifest["label_status"], "hashes": "verified"}


if __name__ == "__main__":
    raise SystemExit(main())
