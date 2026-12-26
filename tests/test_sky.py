import numpy as np

from services import sky


def vectors(count, seed=1):
    centres = np.random.default_rng(0).normal(size=(4, 16)) * 4
    return centres[np.arange(count) % 4] + np.random.default_rng(seed).normal(size=(count, 16))


def rows(data):
    return [{"note_id": f"N{i:03}", "digest": str(i), "vector": str(list(map(float, v)))} for i, v in enumerate(data)]


def test_layout_is_stable_and_keeps_the_centre_clear():
    for count in (1, 2, 7, 60):
        points, groups = sky.layout(vectors(count))
        again, _ = sky.layout(vectors(count))
        assert points.shape == (count, 3) and len(groups) == count
        assert np.isfinite(points).all() and np.allclose(points, again)
        assert np.linalg.norm(points, axis=1).min() >= sky.CLEAR_RADIUS - 1e-6


def test_layout_keeps_similar_notes_together():
    points, _ = sky.layout(vectors(60))
    distances = np.linalg.norm(points[:, None] - points[None], axis=-1)
    np.fill_diagonal(distances, np.inf)
    nearest = distances.argmin(axis=1)
    assert np.mean(nearest % 4 == np.arange(60) % 4) > 0.9


def test_similar_notes_follow_embeddings():
    ids = [f"N{i:03}" for i in range(40)]
    similar = sky.similar_notes(ids, vectors(40))
    for i, note in enumerate(ids):
        assert len(similar[note]) == sky.SIMILAR and note not in similar[note]
        assert all(int(other[1:]) % 4 == i % 4 for other in similar[note])
    assert sky.similar_notes(["A"], vectors(1)) == {"A": []}
    assert sky.similar_notes([], np.array([])) == {}


def test_only_changed_notes_move(monkeypatch):
    data = rows(vectors(40))
    first = sky.build("a", data[:39], [])
    monkeypatch.setattr(sky, "_state", first)
    data[3]["digest"] = "edited"
    second = sky.build("b", data, [])
    assert set(second["stars"]) == {row["note_id"] for row in data}
    for note, star in first["stars"].items():
        if note != "N003":
            assert np.array_equal(star[1], second["stars"][note][1])
    removed = sky.build("c", data[1:], [])
    assert "N000" not in removed["stars"]
    assert sky.build("d", [], [])["stars"] == {}


def test_constellation_names_use_shared_words():
    words = [{"сет": "сети", "порт": "порт"}, {"сет": "сеть"}, {"рис": "рис"}, {"рис": "риса"}]
    assert sky.constellation_names([0, 0, 1, 1], words) == {0: "Сети", 1: "Рис"}
