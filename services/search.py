import os
import logging
from pathlib import Path
from functools import lru_cache

import psycopg
from psycopg.rows import dict_row

from services.retrieval import rrf

MODEL = "sentence-transformers/all-MiniLM-L6-v2"
REVISION = "c9745ed1d9f207416be6d2e6f8de32d1f16199bf"
CANDIDATES = 100
MODEL_ID = MODEL + "@" + REVISION
logger = logging.getLogger(__name__)


def connect():
    return psycopg.connect(os.environ["PKB_DATABASE_URL"], row_factory=dict_row, connect_timeout=5)


@lru_cache(maxsize=1)
def model():
    from sentence_transformers import SentenceTransformer
    import torch
    torch.set_num_threads(int(os.getenv("PKB_INFERENCE_THREADS", "4")))
    return SentenceTransformer(MODEL, revision=REVISION, device="cpu")


def embed(text):
    encoder = model()
    if len(encoder.tokenizer.encode(text)) > encoder.max_seq_length:
        raise ValueError("Text exceeds model token limit")
    return str(encoder.encode(text, normalize_embeddings=True).tolist())


def chunk_text(text, tokenizer, size=192, overlap=32):
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("Invalid chunk parameters")
    # Slice the original text by token offsets: decoding an uncased vocabulary loses case and "й".
    offsets = tokenizer(text, add_special_tokens=False, return_offsets_mapping=True)["offset_mapping"]
    chunks = []
    for start in range(0, len(offsets), size - overlap):
        window = offsets[start:start + size]
        chunks.append(text[window[0][0]:window[-1][1]])
        if start + size >= len(offsets):
            break
    return chunks or [text]


def note_chunks(note_id, title, body):
    encoder = model()
    chunks = chunk_text(title + " " + body, encoder.tokenizer)
    if any(len(encoder.tokenizer.encode(chunk)) > encoder.max_seq_length for chunk in chunks):
        raise ValueError("Chunk exceeds model token limit")
    vectors = encoder.encode(chunks, normalize_embeddings=True)
    return [(f"{note_id}-{i}", note_id, chunk, str(vector.tolist()))
            for i, (chunk, vector) in enumerate(zip(chunks, vectors, strict=True))]


def initialize():
    with connect() as db:
        db.execute(Path(__file__).with_name("schema.sql").read_text())
        db.execute("INSERT INTO pkb_corpus(version,model) VALUES ('empty',%s) ON CONFLICT (singleton) DO NOTHING", (MODEL_ID,))


def ingest(folder):
    import hashlib
    from search_metrics.dataset_validator import load_notes, validate_dataset

    validate_dataset(folder)
    notes = load_notes(folder / "notes.jsonl")
    rows = []
    for note in notes:
        rows.extend(note_chunks(note["note_id"], note.get("title", ""), note["text"]))
    version = hashlib.sha256((folder / "manifest.json").read_bytes()).hexdigest()
    initialize()
    with connect() as db:
        db.execute("SELECT version FROM pkb_corpus FOR UPDATE")
        db.execute("DELETE FROM pkb_notes")
        with db.cursor() as cursor:
            cursor.executemany("INSERT INTO pkb_notes(note_id,title,body) VALUES (%s,%s,%s)", [(n["note_id"], n.get("title", ""), n["text"]) for n in notes])
            cursor.executemany("INSERT INTO pkb_chunks VALUES (%s,%s,%s,%s::vector)", rows)
        db.execute("UPDATE pkb_corpus SET version=%s,model=%s", (version, MODEL_ID))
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
                if corpus["model"] != MODEL_ID:
                    raise RuntimeError("Model mismatch")
                vector = embed(query)
            except ValueError:
                raise
            except Exception:
                logger.warning("Embedding retrieval unavailable; using sparse fallback", exc_info=True)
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
