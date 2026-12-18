import argparse
import csv
from pathlib import Path

from search_metrics.dataset_validator import load_notes


def load_queries(path: Path) -> list[tuple[str, str]]:
    queries = []
    seen_ids = set()

    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        required_columns = {"query_id", "query_text"}

        if not required_columns.issubset(reader.fieldnames or []):
            raise ValueError(f"{path}: нужны колонки query_id и query_text.")

        for row in reader:
            query_id = (row["query_id"] or "").strip()
            query_text = (row["query_text"] or "").strip()

            if not query_id or not query_text:
                raise ValueError(
                    f"{path}, строка {reader.line_num}: "
                    "query_id и query_text должны быть заполнены."
                )

            if query_id in seen_ids:
                raise ValueError(
                    f"{path}, строка {reader.line_num}: "
                    f"повторяющийся query_id {query_id!r}."
                )

            seen_ids.add(query_id)
            queries.append((query_id, query_text))

    if not queries:
        raise ValueError(f"{path}: файл не содержит запросов.")

    return queries


def generate_annotation(
    notes_path: Path,
    queries_path: Path,
    output_path: Path,
) -> int:
    notes = load_notes(notes_path)
    queries = load_queries(queries_path)

    # Режим x защищает уже созданный файл с оценками от перезаписи.
    with output_path.open("x", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            "query_id", "query_text", "note_id", "title", "text", "relevance"
        ])

        for query_id, query_text in queries:
            for note in notes:
                writer.writerow([
                    query_id,
                    query_text,
                    note["note_id"],
                    note.get("title", ""),
                    note["text"],
                    "",
                ])

    return len(queries) * len(notes)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Создаёт CSV с парами запросов и заметок для разметки."
    )
    parser.add_argument("notes", type=Path)
    parser.add_argument("queries", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    try:
        count = generate_annotation(args.notes, args.queries, args.output)
    except FileExistsError:
        parser.exit(1, f"Файл {args.output} уже существует. Укажи новое имя.\n")
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"Ошибка: {error}\n")

    print(f"Создано пар: {count}. Файл: {args.output}")


if __name__ == "__main__":
    main()