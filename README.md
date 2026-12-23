# PKB Semantic Search

Semantic search module for a personal knowledge base on PostgreSQL with the pgvector extension, and a comparison of three retrieval strategies on Russian-language personal notes.

**English:** Development of a Semantic Search Module for a Personal Knowledge Base Based on PostgreSQL/pgvector with an Investigation into Search Strategy Effectiveness

**Қазақша:** PostgreSQL/pgvector негізіндегі дербес білім базасына арналған семантикалық іздеу модулін әзірлеу және іздеу стратегияларының тиімділігін зерттеу

**Русский:** Разработка модуля семантического поиска для персональной базы знаний на основе PostgreSQL/pgvector и исследование эффективности стратегий поиска

## Project Status

At MTR the repository contains a working local prototype: PostgreSQL/pgvector retrieval, note CRUD, local embeddings, React search and comparison, and development-only pilot evaluation. See [MTR checklist](docs/mtr/submission_checklist.md) and [Windows setup](docs/mtr/windows_setup.md).

Core prototype components:

- Search module with three retrieval strategies: sparse (full-text search), dense (pgvector) and hybrid (Reciprocal Rank Fusion)
- Embedding service: model selection and comparison, chunking
- React interface for comparing strategies on one query
- Evaluation of retrieval strategies with Precision@K, Recall@K and MRR on a labeled query set
- Unit tests for the retrieval and metrics code

## Problem Statement

Users of a personal knowledge base often remember the meaning of a note but not its exact wording. Keyword search only matches exact terms and does not account for paraphrasing or synonyms. Personal notes are short and informal, while most retrieval methods have been evaluated on news and web text, so their effectiveness on this kind of data needs separate measurement.

The project compares three retrieval strategies implemented on one PostgreSQL database with the pgvector extension, on a corpus of Russian-language personal notes:

- **Sparse retrieval:** full-text search in PostgreSQL.
- **Dense retrieval:** embedding similarity search via pgvector (cosine distance, HNSW index).
- **Hybrid retrieval:** Reciprocal Rank Fusion (RRF) of the sparse and dense result lists.

The research question is which strategy returns relevant notes higher in the list, and under which conditions. The answer is based on a labeled query set and reported with Precision@K, Recall@K and MRR.

## Target Users

- Researchers and students who maintain personal note collections.
- Knowledge workers accumulating unstructured notes.
- Users who need search by meaning rather than by exact keywords.

## Expected Outcomes

- Working semantic search module on PostgreSQL/pgvector (sparse, dense, hybrid).
- Labeled query set and reproducible evaluation protocol.
- Comparative evaluation of the three strategies (Precision@K, Recall@K, MRR) on Russian-language personal notes.
- Comparison of pretrained embedding models for the personal-notes domain.
- Unit tests for the retrieval and metrics code.

## Team and Responsibilities

**Adilbekuly Daniyal** (SE-2407), Backend and Database. Schema and migrations in PostgreSQL with pgvector, HNSW/IVFFlat indexes, the three retrieval strategies (sparse, dense, hybrid with RRF), the search API contract and the `/search` endpoint.

**Tapishev Daniyal** (SE-2407), ML and Frontend. Embedding model selection and comparison, chunking, the embedding service with caching and error handling, the React interface for comparing strategies.

**Marat Erkanat** (SE-2407), Data Engineering and Evaluation. Labeled query set and labeling protocol, data loading and checks, baseline queries, Precision@K, Recall@K and MRR, the `/search/compare` endpoint, the view of experiment results.

**Academic supervisor:** Айтмұханбетова Эльвира Айтмұханбетқызы

**Project management:** YouTrack, [PKB project](https://pkb-team.youtrack.cloud/projects/PKB)

## Repository Structure

- `docs/`: project documents (proposal, requirements, literature review, comparisons, API examples, survey summary)
- `docs/diagrams/`: architecture diagrams as PlantUML sources (`.puml`) and exported images (`.png`)
- `docs/prototype/`: interface prototype screens
- `services/`: backend services (added during the thesis)
- `frontend/`: React application (added during the thesis)

## Documents
- [Project charter](docs/charter.md)
- [Project proposal](docs/proposal.md)
- [Scope, MVP and success criteria](docs/scope.md)
- [User survey summary](docs/survey.md)
- [Requirements](docs/requirements.md)
- [Literature review](docs/literature.md)
- [Comparison of existing systems](docs/existing_systems_comparison.md)
- [Comparison of technologies](docs/comparison_technologies.md)
- [API examples](docs/api_examples.md)
- [Embedding model selection](docs/embedding_model.md)
- [Verification and evaluation plan](docs/verification_plan.md)
- [Project management and risks](docs/project_management.md)
- [AI use statement and log](docs/ai-log.md)

## Tech Stack

- **Database and vector search:** PostgreSQL 16+, pgvector
- **Backend:** Python 3.11+, FastAPI, SQLAlchemy 2.0, Pydantic v2
- **Embeddings:** sentence-transformers (pretrained models; all-MiniLM-L6-v2 as the baseline, alternatives are compared in the study)
- **Frontend:** React 19, Vite
- **Testing and tooling:** pytest, Docker, Docker Compose

## Services

| Service | Port | Status |
|---|---|---|
| Search Engine and Notes API | 8002 | working |
| Local embedding module | in-process | working |
| React frontend | 8002 (built), 5173 (Vite dev) | working |

## Quick Start

### MTR working prototype

Follow [Windows setup](docs/mtr/windows_setup.md) for a clean Docker-based installation or the existing portable runtime. Start the dedicated database, initialize/migrate via `python -m services.setup`, import the synthetic fixture, build the React frontend (`npm ci`, `npm run build` inside `frontend`), and start the API. Open `http://127.0.0.1:8002/` for the live application. Use `requirements-mtr.txt` for the tested dependencies. The [MTR demo script](docs/mtr/demo_script.md) explains the live scenario.

### Historical PA2 proof of concept

Use Python 3.11 or 3.12, Docker with Compose, and a CPU with enough memory for the local model. The PoC uses an isolated PostgreSQL database. The `--index` command replaces the PoC corpus tables atomically, so use only a dedicated development database.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-pa2.txt
$env:PKB_DB_PASSWORD = Read-Host 'Local database password'
$env:PKB_DATABASE_URL = 'host=localhost port=5432 dbname=pkb user=pkb password=' + $env:PKB_DB_PASSWORD
docker compose up -d
python -m search_metrics.dataset_validator datasets/synthetic_v1
python -m search_metrics.pilot_demo --index
python -m uvicorn services.api:app --host 127.0.0.1 --port 8002
```

The first indexing command downloads weights for the pinned local model. After setup, set `HF_HUB_OFFLINE=1` for offline execution. Open `http://127.0.0.1:8002/docs` for OpenAPI and `GET /health`, `POST /search`, `POST /search/compare`. From another terminal:

```powershell
python -m search_metrics.benchmark --split dev --output pilot-dev.json
python -m pytest -q
```

The benchmark reports real API results, raw rankings and timing. The public synthetic fixture has provisional judgments. Record development configuration before considering a held-out run. See [PA2 SRS](docs/pa2/srs.md), [evaluation plan](docs/pa2/verification_plan.md), and [submission checklist](docs/pa2/submission_checklist.md).

Current MTR evidence: 15 pytest tests passed (including actual database and embedding integration), 120 notes and 120 vectors indexed, two live browser scenarios passed (pilot search and full note lifecycle), 60 development-only benchmark trials. See `docs/mtr/evidence/`. The final confirmatory evaluation and actual sprint/cost records remain pending.
