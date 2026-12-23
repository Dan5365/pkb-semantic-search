# Verification and evaluation plan

Research question: which retrieval strategy ranks relevant Russian personal notes highest, and under which query conditions? Baseline is PostgreSQL Russian FTS, OR-connected normalized lexemes, ts_rank_cd normalization 0 and note ID tie-break. Exact cosine dense retrieval is the quality control. Hybrid RRF c=60 combines top 100 unique notes per strategy. HNSW is a separate approximation experiment.

Pilot synthetic_v1: 120 notes, 60 queries, 7200 pairs, 20 development and 40 test queries, 74 provisional positives. This public fixture cannot establish independent effectiveness. Real consented notes and independent double annotation are planned. Freeze query families, dataset SHA-256, qrels, model revisions, tokenizer, chunk length/overlap, candidate depth, seeds, database/runtime versions and commit before final experiments. Use development queries for model/chunk selection; test only once after freezing.

Primary H1: hybrid MRR@10 exceeds both controls by ≥0.03 and Holm-adjusted paired permutation p<0.05. H2: multilingual model improves dense Recall@10 over all-MiniLM-L6-v2 by ≥0.03, secondary paired p<0.05. H3 exploratory: dense benefits paraphrases, sparse exact terms; describe subgroup P@5 and sample sizes. Use paired sign swaps and paired percentile bootstrap (10,000, seed 20261024, family unit). Report effects and 95% intervals; no superiority claim without evidence. Preserve original revised report section 9 protocol.

Precision@K divides hits by K; Recall@K divides by all relevant notes; MRR@10 averages reciprocal first relevant rank. Report P@5/10, R@5/10, MRR@10, median and P95 latency, raw rankings and failure counts. No degraded response is counted as genuine dense/hybrid. Benchmarks in repository implement initial pilot metrics. Statistical analysis and independent final data remain planned.

Reference proposed workload: CPU, 16 GB RAM, SSD, four inference threads, one client, 5000 chunks, 100 distinct Russian queries, 20 warm-up calls then five shuffled passes (500 timed calls). Target search p95 ≤2 s, comparison ≤5 s, encoding ≤0.75 s. Record cold start and memory separately. HNSW gate: mean chunk-level Recall@100 ≥0.95 vs exact on dev; tune ef_search only on dev, retain exact if gate fails. Supervisor confirmation pending.

Functional and integration tests map to TC-01–18 in SRS. Test output is in evidence/. Performance integration is pending environment setup.
