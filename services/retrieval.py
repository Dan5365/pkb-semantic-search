"""Shared deterministic note-level fusion."""
from collections import defaultdict


def rrf(*rankings, k=10, constant=60):
    scores = defaultdict(float)
    records = {}
    for ranking in rankings:
        seen = set()
        for row in ranking:
            note = row["note_id"]
            if note in seen:
                continue
            seen.add(note)
            scores[note] += 1 / (constant + len(seen))
            records.setdefault(note, row)
    return [records[note] | {"score": scores[note]} for note in sorted(scores, key=lambda note: (-scores[note], note))[:k]]
