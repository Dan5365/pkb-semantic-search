# Addendum for `docs/comparison_technologies.md` — Extra Alternatives per Decision

PA1 requires **3+ key technical decisions with 2–3 alternatives each**. In the current `docs/comparison_technologies.md`:
- **Decision 1 (Vector Storage):** 3 options total (`pgvector`, `Qdrant`, `FAISS`) → ✅ 2 alternatives.
- **Decision 2 (Vector Index Type):** 2 options total (`HNSW`, `IVFFlat`) → ⚠️ only 1 alternative.
- **Decision 3 (Fusion Strategy):** 2 options total (`RRF`, `Weighted sum`) → ⚠️ only 1 alternative.

Add the options below so every decision explicitly compares **3 options (2 alternatives against the chosen design)**.

---

## Decision 2 Addition — Vector Index Type: Option 3 (`Exact Sequential Scan`)

| Criterion | HNSW *(Chosen)* | IVFFlat *(Alternative 1)* | Exact / Flat Scan *(Alternative 2)* |
| :--- | :--- | :--- | :--- |
| **Search complexity** | Sub-linear / logarithmic (`O(log N)`) | Reduced via `lists` / `probes` | Linear (`O(N)`) |
| **Recall** | High at low latency (`ef_search` tunable) | Lower unless `probes` approaches `lists` | 100% exact ground truth |
| **Build time & memory** | Slower build, higher RAM overhead | Faster build, lower memory | Zero index build, zero extra RAM |
| **Best use case** | Interactive search + growing corpus | Memory-constrained larger corpora | Small fixtures (<1k vectors) & ANN ground-truth evaluation |

**Rationale:** Exact sequential scan is **not** selected as the primary production index because query latency scales linearly as the corpus grows. However, it is retained as a **diagnostic baseline** inside `docs/verification_plan.md` to verify HNSW neighbor overlap (`Recall@10` of ANN vs. exact scan ≥ 0.95).

---

## Decision 3 Addition — Combining Sparse & Dense Results: Option 3 (`Cross-Encoder Reranking`)

| Criterion | Reciprocal Rank Fusion, `k = 60` *(Chosen)* | Weighted Score Sum *(Alternative 1)* | Cross-Encoder Reranking *(Alternative 2)* |
| :--- | :--- | :--- | :--- |
| **Score calibration needed** | No (rank-only) | Yes (normalize BM25 + cosine) | No (joint query-note score) |
| **Labeled training data needed** | No | Yes (to tune weights `α`) | No for pretrained; yes for domain tuning |
| **Latency overhead** | Negligible (<1 ms in SQL/Python) | Negligible | High (transformer forward pass per candidate pair on CPU) |
| **Accuracy ceiling** | Strong unsupervised baseline | Can beat RRF when tuned (Bruch et al., 2024) | Highest potential precision on top-K |

**Rationale:** A cross-encoder reranker is **not** selected for MVP because running joint transformer inference over top-20–50 Russian-language note candidates adds significant CPU latency on local Docker Compose and introduces a second heavy ML model into the pipeline. RRF provides a fast, zero-tuning, reproducible baseline; cross-encoder reranking is documented as a clear future improvement.
