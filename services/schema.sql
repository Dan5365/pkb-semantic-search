CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS pkb_notes (
    note_id text PRIMARY KEY,
    title text NOT NULL,
    body text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    search_vector tsvector GENERATED ALWAYS AS (to_tsvector('russian', title || ' ' || body)) STORED
);
CREATE TABLE IF NOT EXISTS pkb_chunks (
    chunk_id text PRIMARY KEY,
    note_id text NOT NULL REFERENCES pkb_notes(note_id) ON DELETE CASCADE,
    text text NOT NULL,
    embedding vector(384) NOT NULL
);
CREATE TABLE IF NOT EXISTS pkb_corpus (
    singleton boolean PRIMARY KEY DEFAULT true CHECK (singleton),
    version text NOT NULL,
    model text NOT NULL
);
CREATE INDEX IF NOT EXISTS pkb_fts ON pkb_notes USING gin(search_vector);
CREATE INDEX IF NOT EXISTS pkb_hnsw ON pkb_chunks USING hnsw(embedding vector_cosine_ops) WITH (m=16, ef_construction=64);
-- Idempotent MTR migration for installations created during PA2.
ALTER TABLE pkb_notes ADD COLUMN IF NOT EXISTS revision integer NOT NULL DEFAULT 1;
ALTER TABLE pkb_notes ADD COLUMN IF NOT EXISTS updated_at timestamptz NOT NULL DEFAULT now();
