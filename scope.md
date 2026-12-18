# Project Scope, MVP & Measurable Success Criteria

**Project:** PKB Semantic Search  
**Related Documents:** `docs/proposal.md`, `docs/requirements.md`, `docs/verification_plan.md`  
**Status:** PA1 Baseline

---

## 1. In Scope (MVP Boundaries)

- Search over **single-user plain-text / Markdown personal notes** (Russian-language primary evaluation corpus).
- **Single PostgreSQL 16+ database with `pgvector`** storing note text, metadata, FTS vectors, and dense embeddings.
- **Three search strategies** exposed via FastAPI:
  1. **Sparse:** PostgreSQL Full-Text Search (`russian` dictionary, `GIN` index, `ts_rank_cd`).
  2. **Dense:** Vector cosine similarity search (`HNSW` index, `pgvector`).
  3. **Hybrid:** Reciprocal Rank Fusion (`RRF`, `k = 60`) combining sparse and dense rankings.
- **Pretrained embedding service** (`sentence-transformers`) supporting at least a baseline model (`all-MiniLM-L6-v2`) and a multilingual candidate for Russian comparison.
- **Web interface** (React 19 + Vite) showing search results side-by-side for all three strategies on the same query.
- **Reproducible evaluation pipeline** computing `Precision@K`, `Recall@K` (`K = 1, 5, 10`), `MRR` / `MRR@10`, and latency (`p50`, `p95`).
- **Local containerization** via Docker Compose for repeatable setup.

## 2. Out of Scope

- Mobile applications or native desktop clients.
- Multi-user authentication, team collaboration, and cross-device cloud synchronization.
- Indexing of binary attachments (PDFs, images, audio, video).
- Training or fine-tuning custom embedding models from scratch.
- Large-scale production cloud deployment, auto-scaling, or high-availability clustering.
- LLM-based RAG answer generation (this project evaluates *retrieval*, not generation).

## 3. Measurable Success Criteria (MVP Acceptance Targets)

> *Note:* Targets below define acceptance thresholds for the **final evaluation corpus** (≥100 Russian notes, 60 labeled queries: 20 dev + 40 held-out test) described in `docs/verification_plan.md`. Actual experimental values remain `Not measured` until implementation completes.

| Category | Metric | Target Threshold | Verification Method |
| :--- | :--- | :--- | :--- |
| **Data Readiness** | Corpus & query set size | ≥ 100 notes; 60 queries (20 dev / 40 test) | Versioned dataset in repository; dual-annotator binary labels (0/1) |
| **Retrieval Effectiveness** | Relative Hybrid vs. Sparse/Dense (`MRR@10`, `Recall@10`) | Report all 3 strategies; test H1/H2/H3 at `α = 0.05` | **Wilcoxon signed-rank test** (paired per-query differences) or paired bootstrap (10,000 resamples) |
| **Absolute Baseline Quality** | `Recall@10` on held-out test set | ≥ 0.70 for best strategy (target ≥ 0.80 for hybrid with multilingual model) | Evaluation script on held-out 40-query split |
| **ANN Fidelity** | HNSW vs. exact scan overlap (`Recall@10` of ANN) | ≥ 0.95 neighbor overlap with exact sequential scan | Diagnostic comparison script + `EXPLAIN` confirming HNSW index scan |
| **Query Latency** | `p95` end-to-end search latency (excl. cold start) | ≤ 300 ms for Sparse/Dense/Hybrid on local Docker Compose | 1 client, 10 warm-up queries, 5 measured runs per query |
| **Reproducibility** | One-command launch & automated checks | `docker compose up` starts all services; `pytest` passes 100% | Clean-machine verification & CI log |

## 4. Hypothesis Testing Rule (Closing `literature.md` Gap)

To evaluate hypotheses **H1–H3** from `docs/literature.md`:
- Compute per-query metric deltas (`Δ = metric_A(q) - metric_B(q)`) on the held-out test set (`n = 40`).
- Apply the two-sided **Wilcoxon signed-rank test** (`α = 0.05`) without assuming normality.
- Report both the `p`-value and effect size / mean delta; if `p ≥ 0.05`, treat the hypothesis as **not statistically supported** on this corpus rather than overclaiming an improvement.
