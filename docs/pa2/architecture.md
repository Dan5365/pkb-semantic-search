# Architecture description

Stakeholders: note author (fast, understandable local search), evaluator (frozen comparisons), maintainer (consistent indexing and reproducibility), supervisor (traceable evidence). PA2 PoC uses a single FastAPI process, in-process local embedding model and PostgreSQL container; React and full Notes API remain planned.

| View | Purpose/elements | Alternatives | Requirements and implementation |
|---|---|---|---|
| [System context](../diagrams/pa2_context.svg) ([source](../diagrams/pa2_context.puml)) | Note author, Local PKB search, PostgreSQL / pgvector, Evaluator | Remote hosted search | FR-08/09; services/api.py |
| [Use cases](../diagrams/pa2_usecase.svg) ([source](../diagrams/pa2_usecase.puml)) | Note author, Search / select strategy, Compare three strategies, Evaluator, Offline annotation / metrics | Separate search interfaces | FR-06/08/09; prototype and CLI |
| [Components](../diagrams/pa2_components.svg) ([source](../diagrams/pa2_components.puml)) | React / HTML prototype, FastAPI search, Local embedding, PostgreSQL / pgvector, Evaluation CLI | Separate embedding service | FR-03–06; services/search.py |
| [Local deployment](../diagrams/pa2_deployment.svg) ([source](../diagrams/pa2_deployment.puml)) | Browser (planned UI), Python host :8002, Model cache / CPU, DB container :5432, Evaluation CLI | Managed cloud database | NFR-04/06; compose.yaml |
| [Search sequence](../diagrams/pa2_sequence.svg) ([source](../diagrams/pa2_sequence.puml)) | Client, FastAPI, Local model, PostgreSQL | Separate API calls | FR-05/09; services/search.py |
| [Data model](../diagrams/pa2_er.svg) ([source](../diagrams/pa2_er.puml)) | pkb_notes (note_id PK), pkb_chunks (chunk_id PK), pkb_corpus (singleton PK), queries / qrels (offline) | Separate vector store | FR-01–04; services/schema.sql |

The SQL schema uses GIN FTS and 384-dimensional vector chunks. Exact dense quality ranking selects the best chunk per note; RRF fuses unique note rankings with c=60 and stable note ID ties. HNSW index is created for planned deployment audit. READ ONLY repeatable-read transaction ensures one comparison corpus; ingestion uses one transaction. All model inference is local once weights are downloaded. See ADR-001 to ADR-004.

SVG exports are schematic presentations of the corresponding PlantUML views. The sequence and ER source provide detailed UML syntax and fields.

