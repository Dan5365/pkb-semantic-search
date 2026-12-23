# Technology Comparison

**Project:** PKB Semantic Search  
**Author:** Daniyal Adilbekuly, SE-2407  
**Date:** October 2026 (Updated December 2026)

## 1. Purpose

This document compares the three key technical decisions of the PKB Semantic Search module: where vectors are stored, which vector index is used, and how results of sparse and dense retrieval are combined. For each decision, three options (chosen technology plus two reasonable alternatives) are evaluated against project requirements, along with the trade-offs measured in the verification plan (`docs/verification_plan.md`, PKB-15).

The comparison is based on documented properties of each technology. Quality and latency are measured empirically on the project's own evaluation set.

## 2. Decision 1: Vector Storage

| Option | Strengths | Limitations for this project |
|---|---|---|
| **pgvector in PostgreSQL** *(chosen)* | Vectors are stored in the same database as notes and metadata. Filtering by note attributes and joining with full-text search use one query engine. No second system to synchronise. | Less specialised than dedicated vector databases; large-scale tuning is limited. Not needed at the expected personal-notes corpus size. |
| **Qdrant** *(alternative 1)* | Dedicated vector database with its own filtering and payload model. Built for large vector collections. | Requires a separate service and synchronisation with PostgreSQL. Adds deployment and consistency overhead outside the scope of the thesis. |
| **FAISS** *(alternative 2)* | Fast similarity search library, widely used in research. | A library, not a database. Persistence, transactions, metadata, and filtering must be implemented manually. |

**Chosen:** `pgvector` in PostgreSQL. The project's central question is comparing sparse, dense, and hybrid retrieval inside one PostgreSQL database, so keeping all data in one place makes the comparison fair, self-contained, and reproducible on local Docker Compose.

## 3. Decision 2: Vector Index Type

| Option | Search Complexity | Recall | Build Time & Memory | Limitations / Role |
|---|---|---|---|---|
| **HNSW** *(chosen)* | Sub-linear / logarithmic (`O(log N)`) | High at low latency (`ef_search` tunable) | Slower build and higher RAM overhead than IVFFlat | Chosen primary index: avoids per-dataset `lists`/`probes` tuning and preserves high recall for fair strategy comparison |
| **IVFFlat** *(alternative 1)* | Reduced via `lists` / `probes` | Lower unless `probes` approaches `lists` | Faster build and smaller memory footprint | Requires tuning `lists`/`probes` and rebuilding as data shifts |
| **Exact / Flat Sequential Scan** *(alternative 2)* | Linear (`O(N)`) | 100% exact ground truth | Zero index build, zero extra RAM | Does not scale to larger note collections; retained only as a diagnostic baseline in `docs/verification_plan.md` to verify HNSW neighbor overlap (`Recall@10` vs. exact scan ≥ 0.95) |

**Chosen:** HNSW. The corpus of personal notes is small to medium, so build time and memory are not the main constraints. Recall matters more for a retrieval comparison, because missing relevant notes would bias the metrics.

**Trade-off to measure:** HNSW neighbor overlap vs. exact sequential scan, plus query latency and build overhead.

## 4. Decision 3: Combining Sparse and Dense Results

| Option | Score Calibration Needed | Labelled Training Data Needed | Latency Overhead | Limitations / Role |
|---|---|---|---|---|
| **Reciprocal Rank Fusion (RRF, `k = 60`)** *(chosen)* | No (rank-only) | No | Negligible (<1 ms in SQL/Python) | Ignores raw score magnitudes, but provides a fast, zero-tuning, reproducible hybrid baseline [1] |
| **Weighted Sum of Normalised Scores** *(alternative 1)* | Yes (normalise BM25/FTS + cosine) | Yes (to tune weights `α`) | Negligible | Can outperform RRF when tuned [2], but risks overfitting on a small corpus and gives hybrid an unfair tuning advantage |
| **Cross-Encoder Reranking** *(alternative 2)* | No (joint query–note score) | No for pretrained; yes for domain tuning | High (transformer forward pass per candidate pair on CPU) | Strong top-K precision ceiling, but adds significant CPU latency and a second heavy ML model on local Docker Compose; documented as future work |

**Chosen:** Reciprocal Rank Fusion (`k = 60`). It requires no training data or weight tuning, keeping the hybrid strategy directly comparable to the untuned sparse and dense strategies.

**Trade-off to measure:** Whether RRF improves `Precision@K`, `Recall@K`, and `MRR` over the sparse and dense strategies on the project evaluation set; if not, the result is reported as observed.

## 5. Summary

| Decision | Chosen Option | Alternatives Considered | Main Reason | Measured in PKB-15 |
|---|---|---|---|---|
| Vector storage | `pgvector` in PostgreSQL | Qdrant, FAISS | Single database, fair and reproducible comparison | End-to-end query latency |
| Vector index | HNSW | IVFFlat, Exact Sequential Scan | High recall without partition tuning | ANN overlap (`Recall@10`), latency |
| Result fusion | Reciprocal Rank Fusion (`k = 60`) | Weighted score sum, Cross-encoder reranking | Zero-tuning baseline, low CPU latency | `Precision@K`, `Recall@K`, `MRR` |

## 6. References

[1] G. V. Cormack, C. L. A. Clarke, and S. Büttcher, "Reciprocal rank fusion outperforms Condorcet and individual rank learning methods," in *Proc. 32nd Int. ACM SIGIR Conf. Res. Develop. Inf. Retrieval (SIGIR '09)*, New York, NY, USA, 2009, pp. 758–759, doi: 10.1145/1571941.1572114.

[2] S. Bruch, S. Gai, and A. Ingber, "An analysis of fusion functions for hybrid retrieval," *ACM Trans. Inf. Syst.*, vol. 42, no. 1, Art. no. 20, pp. 1–35, 2024, doi: 10.1145/3596512.

[3] Yu. A. Malkov and D. A. Yashunin, "Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs," *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 42, no. 4, pp. 824–836, Apr. 2020, doi: 10.1109/TPAMI.2018.2889473.

[4] pgvector Contributors, "pgvector: Open-source vector similarity search for PostgreSQL," GitHub Documentation. [Online]. Available: https://github.com/pgvector/pgvector
