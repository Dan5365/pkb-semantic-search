"""Three-dimensional map of notes built from their stored embeddings."""
import hashlib
import json
import re
from collections import Counter
from threading import Lock

import numpy as np

from services.search import connect

NEIGHBOURS = 12
NOTES_PER_CONSTELLATION = 8
SIMILAR = 4
CLEAR_RADIUS = 0.62  # The interface draws an object in the centre, so stars stay out of it.
# The names are only hints, so frequent verb and adjective endings are enough to prefer nouns.
NOT_NOUN = re.compile(r"(ть|ться|ла|ли|ло|ил|ал|ел|ыл|ет|ют|ут|ит|ят|ый|ий|ая|ое|ее|ые|ие|ого|его|ому|ему|ых|их|ую|юю|ной|но|ся)$")

_lock = Lock()
_state = None


def centred(vectors):
    """Remove the common direction, which otherwise makes a few notes neighbours of everything."""
    shifted = vectors - vectors.mean(axis=0)
    return shifted / np.maximum(np.linalg.norm(shifted, axis=1, keepdims=True), 1e-9)


def spread(points):
    points = points - points.mean(axis=0)
    radius = np.maximum(np.linalg.norm(points, axis=1, keepdims=True), 1e-9)
    points, radius = points / np.percentile(radius, 90), radius / np.percentile(radius, 90)
    return points / radius * np.sqrt(1.1 * radius**2 + CLEAR_RADIUS**2)


def layout(vectors):
    """Return star positions and constellation numbers. The result is the same for the same input."""
    count = len(vectors)
    if count == 1:
        return np.array([[CLEAR_RADIUS, 0.0, 0.0]]), np.zeros(1, dtype=int)
    unit = centred(vectors)
    if count < 3 * NEIGHBOURS:
        # Too few notes for t-SNE: take the three main directions instead.
        left, sizes, _ = np.linalg.svd(unit, full_matrices=False)
        points = np.zeros((count, 3))
        kept = min(3, len(sizes))
        points[:, :kept] = left[:, :kept] * sizes[:kept]
    else:
        from sklearn.manifold import TSNE
        points = TSNE(3, perplexity=NEIGHBOURS, metric="cosine", init="pca", random_state=0).fit_transform(unit)
    points = spread(points)
    groups = max(1, round(count / NOTES_PER_CONSTELLATION))
    if groups == 1:
        return points, np.zeros(count, dtype=int)
    from sklearn.cluster import AgglomerativeClustering
    return points, AgglomerativeClustering(groups, linkage="ward").fit(points).labels_


def similar_notes(ids, vectors):
    """Closest notes by the embeddings themselves: three coordinates cannot keep all of these distances."""
    if not ids:
        return {}
    unit = centred(vectors)
    scores = unit @ unit.T
    np.fill_diagonal(scores, -np.inf)
    order = np.argsort(-scores, axis=1, kind="stable")[:, :min(SIMILAR, len(ids) - 1)]
    return {note: [ids[i] for i in row] for note, row in zip(ids, order)}


def constellation_names(groups, words):
    """Name each group by up to two words that are frequent in it and rare elsewhere.

    words holds one {lexeme: written form} dictionary for each note.
    """
    everywhere = Counter(lexeme for note in words for lexeme in note)
    names, used = {}, set()
    for group in sorted(set(groups), key=lambda g: (list(groups).count(g), g)):
        members = [note for note, own in zip(words, groups) if own == group]
        inside = Counter(lexeme for note in members for lexeme in note)
        shared = [lexeme for lexeme in inside if inside[lexeme] > 1 and lexeme not in used]
        best = sorted(shared, key=lambda x: (-inside[x] ** 2 / everywhere[x], x))[:2]
        used.update(best)
        forms = [min((note[x] for note in members if x in note), key=lambda form: (len(form), form)) for x in best]
        title = ", ".join(form if form.isupper() else form.lower() for form in forms)
        names[int(group)] = title[:1].upper() + title[1:]
    return names


def place_near(state, key, vector, vectors, ids):
    """Put a new or edited note beside its closest neighbour, so that the rest of the sky stays still."""
    known = [i for i, note in enumerate(ids) if note in state["stars"]]
    unit = centred(vectors)
    target = unit[vector]
    closest = max(known, key=lambda i: float(unit[i] @ target))
    position, group = state["stars"][ids[closest]][1:]
    shift = np.frombuffer(hashlib.sha256(key.encode()).digest()[:3], dtype=np.uint8) / 255 - 0.5
    return position + 0.16 * shift / max(np.linalg.norm(shift), 1e-9), group


def read_corpus():
    with connect() as db:
        db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        corpus = db.execute("SELECT version FROM pkb_corpus").fetchone()
        if not corpus:
            raise RuntimeError("Corpus not indexed")
        if _state and _state["version"] == corpus["version"]:
            return corpus["version"], None, None
        rows = db.execute("""
            SELECT note_id, md5(title || ' ' || body) AS digest, avg(embedding)::text AS vector
            FROM pkb_notes JOIN pkb_chunks USING(note_id) GROUP BY note_id ORDER BY note_id
        """).fetchall()
        words = db.execute("""
            SELECT note_id, word, (ts_lexize('russian_stem', lower(word)))[1] AS lexeme
            FROM pkb_notes CROSS JOIN LATERAL regexp_matches(title || ' ' || body, '[[:alpha:]]{4,}', 'g') AS found(words)
            CROSS JOIN LATERAL (SELECT found.words[1]) AS single(word)
        """).fetchall()
        return corpus["version"], rows, words


def build(version, rows, words):
    ids = [row["note_id"] for row in rows]
    digests = {row["note_id"]: row["digest"] for row in rows}
    vectors = np.array([json.loads(row["vector"]) for row in rows], dtype=float)
    old = _state["stars"] if _state else {}
    kept = {note: star for note, star in old.items() if digests.get(note) == star[0]}
    moved = [i for i, note in enumerate(ids) if note not in kept]
    if kept and len(moved) <= max(5, len(ids) // 10):
        base = {"stars": dict(kept)}
        stars = dict(kept)
        for i in moved:
            position, group = place_near(base, ids[i] + digests[ids[i]], i, vectors, ids)
            stars[ids[i]] = (digests[ids[i]], position, group)
        names = _state["names"]
    elif ids:
        points, groups = layout(vectors)
        stars = {note: (digests[note], points[i], int(groups[i])) for i, note in enumerate(ids)}
        forms = {note: {} for note in ids}
        for row in words:
            if row["lexeme"] and not NOT_NOUN.search(row["word"].lower()):
                known = forms[row["note_id"]].get(row["lexeme"], row["word"])
                forms[row["note_id"]][row["lexeme"]] = min(known, row["word"], key=lambda w: (len(w), w))
        names = constellation_names([stars[note][2] for note in ids], [forms[note] for note in ids])
    else:
        stars, names = {}, {}
    return {"version": version, "stars": stars, "names": names, "similar": similar_notes(ids, vectors)}


def note_map():
    """Positions change only for notes that changed. A restart or a new import lays the whole sky out again."""
    global _state
    with _lock:
        version, rows, words = read_corpus()
        if rows is not None:
            _state = build(version, rows, words)
        return {
            "corpus_version": version,
            "constellations": [{"id": group, "name": name} for group, name in sorted(_state["names"].items())],
            "stars": [{"note_id": note, "position": [round(float(x), 4) for x in position], "constellation": group,
                       "similar": _state["similar"][note]}
                      for note, (_, position, group) in sorted(_state["stars"].items())],
        }
