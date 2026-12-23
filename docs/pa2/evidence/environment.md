# Execution evidence

Audit date: 23 December 2026. Windows, existing Python 3.13.14 virtual environment. The checked-out branch is feature/pa2, baseline 4640bbc. `git ls-remote origin refs/heads/main` returned 4640bbc6640656fecab2dbf710e13029a29cf4e0.

Executed commands:

- `python -m search_metrics.dataset_validator datasets/synthetic_v1` — 120 notes, 60 queries, 7200 labels, 20/40 split, 74 positives, SHA-256 verified, provisional labels.
- `python -m pytest -q` — 9 passed, one dependency deprecation warning. Dispatch and failure tests use isolated fixtures.
- `python -m compileall -q search_metrics services` — exit 0.
- Microsoft Word pagination — final document 9 pages, 7 tables, 3 inline figures. Section boundaries were checked in Word. Full visual page rendering was not completed because the PDF export stalled; the background instance created for this check was stopped.

Docker, psql and PostgreSQL/Docker Windows services were not found. No PostgreSQL/pgvector instance or local embedding weights were available to execute indexing or real search. Therefore no database integration, HNSW audit, retrieval metrics or latency measurements are included. The reproducible PoC commands are in README.md; the pilot configuration is in docs/pa2/evaluation_configuration.json.
