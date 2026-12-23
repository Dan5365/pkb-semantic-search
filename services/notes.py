"""Note CRUD. Note and chunk writes commit atomically with the corpus version."""
from uuid import uuid4

from services.search import MODEL_ID, connect, note_chunks

FIELDS = "note_id,title,body,revision,created_at,updated_at"


class NoteMissing(Exception):
    pass


class RevisionConflict(Exception):
    pass


def list_notes():
    with connect() as db:
        return db.execute(f"SELECT {FIELDS} FROM pkb_notes ORDER BY updated_at DESC,note_id").fetchall()


def get_note(note_id):
    with connect() as db:
        row = db.execute(f"SELECT {FIELDS} FROM pkb_notes WHERE note_id=%s", (note_id,)).fetchone()
        if row is None:
            raise NoteMissing(note_id)
        return row


def lock_corpus(db):
    state = db.execute("SELECT model FROM pkb_corpus FOR UPDATE").fetchone()
    if state is None or state["model"] != MODEL_ID:
        raise RuntimeError("Initialize a compatible corpus first")


def bump_corpus(db):
    db.execute("UPDATE pkb_corpus SET version=%s", (str(uuid4()),))


def write_note(title, body, note_id=None, expected_revision=None):
    creating = note_id is None
    note_id = note_id or str(uuid4())
    with connect() as db:
        lock_corpus(db)
        if not creating:
            old = db.execute("SELECT revision FROM pkb_notes WHERE note_id=%s FOR UPDATE", (note_id,)).fetchone()
            if old is None:
                raise NoteMissing(note_id)
            if expected_revision is not None and old["revision"] != expected_revision:
                raise RevisionConflict(note_id)
        rows = note_chunks(note_id, title, body)
        if creating:
            result = db.execute(f"INSERT INTO pkb_notes(note_id,title,body) VALUES (%s,%s,%s) RETURNING {FIELDS}", (note_id,title,body)).fetchone()
        else:
            result = db.execute(f"UPDATE pkb_notes SET title=%s,body=%s,revision=revision+1,updated_at=now() WHERE note_id=%s RETURNING {FIELDS}", (title,body,note_id)).fetchone()
            db.execute("DELETE FROM pkb_chunks WHERE note_id=%s", (note_id,))
        with db.cursor() as cursor:
            cursor.executemany("INSERT INTO pkb_chunks VALUES (%s,%s,%s,%s::vector)", rows)
        bump_corpus(db)
        return result


def delete_note(note_id):
    with connect() as db:
        lock_corpus(db)
        if db.execute("DELETE FROM pkb_notes WHERE note_id=%s", (note_id,)).rowcount == 0:
            raise NoteMissing(note_id)
        bump_corpus(db)
