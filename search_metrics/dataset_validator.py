import argparse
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
        notes = load_notes(args.path)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")

    print(f"Проверка пройдена. Заметок: {len(notes)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())