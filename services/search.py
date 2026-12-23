import os
from pathlib import Path
from functools import lru_cache

import psycopg
from psycopg.rows import dict_row

from services.retrieval import rrf

MODEL = "sentence-transformers/all-MiniLM-L6-v2"
REVISION = "c9745ed1d9f207416be6d2e6f8de32d1f16199bf"
CANDIDATES = 100


def connect():
    return psycopg.connect(os.environ["PKB_DATABASE_URL"], row_factory=dict_row)


@lru_cache(maxsize=1)
def model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(MODEL, revision=REVISION, device="cpu")


def embed(text):
    encoder = model()
    if len(encoder.tokenizer.encode(text)) > encoder.max_seq_length:
        raise ValueError("Text exceeds model token limit")
    return str(encoder.encode(text, normalize_embeddings=True).tolist())


def ingest(folder):
    import hashlib
    from search_metrics.dataset_validator import load_notes, validate_dataset

    validate_dataset(folder)
    notes = load_notes(folder / "notes.jsonl")
    encoder = model()
    rows = []
    for note in notes:
        text = note.get("title", "") + " " + note["text"]
        tokens = encoder.tokenizer.encode(text, add_special_tokens=False)
        for i, start in enumerate(range(0, len(tokens), 160)):
            chunk = encoder.tokenizer.decode(tokens[start:start + 192])
            rows.append((f'{note["note_id"]}-{i}', note["note_id"], chunk, embed(chunk)))
            if start + 192 >= len(tokens):
                break
    version = hashlib.sha256((folder / "manifest.json").read_bytes()).hexdigest()
    with connect() as db:
        db.execute(Path(__file__).with_name("schema.sql").read_text())
        db.execute("TRUNCATE pkb_chunks, pkb_notes, pkb_corpus")
        with db.cursor() as cursor:
            cursor.executemany("INSERT INTO pkb_notes(note_id,title,body) VALUES (%s,%s,%s)", [(n["note_id"], n.get("title", ""), n["text"]) for n in notes])
            cursor.executemany("INSERT INTO pkb_chunks VALUES (%s,%s,%s,%s::vector)", rows)
        db.execute("INSERT INTO pkb_corpus(version,model) VALUES (%s,%s)", (version, MODEL + "@" + REVISION))
    return len(rows)


def sparse(db, query):
    return db.execute("""
        WITH q AS (SELECT string_agg(quote_literal(lexeme), ' | ')::tsquery AS value
            FROM unnest(tsvector_to_array(to_tsvector('russian', %s))) AS lexeme)
        SELECT note_id, title, body AS excerpt, NULL::text AS chunk_id,
            ts_rank_cd(search_vector,q.value,0) AS score
        FROM pkb_notes CROSS JOIN q WHERE search_vector @@ q.value
        ORDER BY score DESC, note_id LIMIT %s
    """, (query, CANDIDATES)).fetchall()


def dense(db, vector):
    # Exact quality baseline: aggregate the best chunk before note-level ranking.
    return db.execute("""
        WITH chunks AS (SELECT DISTINCT ON (note_id) note_id, chunk_id, text AS excerpt,
            1 - (embedding <=> %s::vector) AS score FROM pkb_chunks
            ORDER BY note_id, score DESC, chunk_id)
        SELECT chunks.*, title FROM chunks JOIN pkb_notes USING(note_id)
        ORDER BY score DESC, note_id LIMIT %s
    """, (vector, CANDIDATES)).fetchall()


def search(query, strategies, k):
    with connect() as db:
        db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        corpus = db.execute("SELECT version,model FROM pkb_corpus").fetchone()
        if not corpus:
            raise RuntimeError("Corpus not indexed")
        lexical = sparse(db, query) if set(strategies) & {"sparse", "hybrid"} else []
        semantic = []
        degraded = False
        if set(strategies) & {"dense", "hybrid"}:
            try:
                if corpus["model"] != MODEL + "@" + REVISION:
                    raise RuntimeError("Model mismatch")
                vector = embed(query)
            except ValueError:
                raise
            except Exception:
                degraded = True
                lexical = sparse(db, query)
            if not degraded:
                semantic = dense(db, vector)
        lists = {"sparse": lexical, "dense": semantic, "hybrid": rrf(lexical, semantic, k=k)}
        response = {}
        for strategy in strategies:
            effective = "sparse" if degraded else strategy
            rows = lists[effective][:k]
            response[strategy] = dict(requested_strategy=strategy, effective_strategy=effective,
                requested_k=k, returned_count=len(rows), status="degraded" if effective != strategy else "ok",
                score_type={"sparse":"ts_rank_cd", "dense":"cosine_similarity", "hybrid":"rrf"}[effective],
                corpus_version=corpus["version"], model=corpus["model"], index="exact",
                results=[row | {"rank": rank} for rank, row in enumerate(rows, 1)])
            if effective != strategy:
                response[strategy].update(reason="embedding_service_unavailable", fallback="sparse")
        return response
