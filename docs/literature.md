# Literature Review

**Project:** PKB Semantic Search  
**Author:** Daniyal Adilbekuly, SE-2407 (reviewed with Tapishev Daniyal on embeddings/chunking and Marat Yerkanat on evaluation metrics)

## 1. Question of the Review

What is known about three retrieval strategies (sparse, dense, hybrid) and on which data have they been evaluated? Which conditions remain under-explored, in particular short, informal personal notes in Russian?

## 2. Method

Sources were collected through reference chaining (snowballing) from foundational information retrieval works and targeted searches in ACL Anthology, ACM Digital Library, IEEE Xplore, NeurIPS Proceedings, and arXiv covering dense retrieval, rank fusion, vector indexing, multilingual embeddings, and chunking.

All 15 references in Section 7 were checked against primary publication venues and repositories (DOIs, arXiv identifiers, and page ranges).

## 3. Summary of Sources

| # | Source | Type | What it shows | Data and evaluation | Limitation for personal notes | Role in the project |
|---|---|---|---|---|---|---|
| 1 | Karpukhin et al. (2020), DPR [1] | EMNLP, peer-reviewed | Dense retriever trained with a dual encoder beats a Lucene-BM25 system by 9–19 points in top-20 passage retrieval accuracy on open-domain QA | Open-domain QA benchmarks built on Wikipedia; top-k retrieval accuracy | Factoid questions over encyclopedic text; supervised training on question–passage pairs; no personal notes | Motivates dense retrieval (strategy 2) |
| 2 | Cormack, Clarke, Büttcher (2009), RRF [2] | SIGIR, peer-reviewed | Reciprocal Rank Fusion with `k = 60` outperforms individual systems and Condorcet Fuse; needs no training | TREC runs and LETOR 3 (583,850 document–query pairs); MAP and sign test | TREC news and web collections; `k` set on a pilot and not tuned later; no fusion on personal notes | Defines the hybrid strategy (strategy 3) |
| 3 | Robertson & Zaragoza (2009), BM25 and beyond [3] | Monograph, Foundations and Trends in IR (peer-reviewed) | Derivation of BM25 from the probabilistic relevance framework, including term-frequency saturation and length normalisation; typical ranges for `k1` (1.2–2) and `b` (0.5–0.8) | Mostly theoretical, with references to TREC experiments | Assumes term independence; positional information gives little average gain; parameters depend on the collection | Defines the sparse strategy (strategy 1) and baseline principles |
| 4 | Reimers & Gurevych (2019), Sentence-BERT [4] | EMNLP-IJCNLP, peer-reviewed | Siamese BERT networks produce sentence embeddings compared with cosine similarity, much faster than cross-encoders | STS and transfer benchmarks, English | English only; sentences rather than chunked notes | Basis of the embedding model family (`all-MiniLM-L6-v2`) |
| 5 | Malkov & Yashunin (2020), HNSW [5] | IEEE TPAMI, peer-reviewed | Graph-based approximate nearest neighbour index with logarithmic search complexity | Public ANN benchmarks; recall versus query speed | Generic vectors, not text embeddings of personal notes | Justifies the HNSW choice (PKB-5) |
| 6 | Bruch, Gai, Ingber (2024), Fusion functions for hybrid retrieval [6] | ACM TOIS, peer-reviewed | Compares RRF with convex/weighted combination of normalised scores; reports that a tuned weighted combination can outperform RRF | Public retrieval benchmarks, sparse and dense runs | Weights must be tuned on labelled data; relevant trade-off for our untuned RRF | Counter-evidence to RRF; discussed as a limitation and future work |
| 7 | Thakur et al. (2021), BEIR [7] | NeurIPS Datasets & Benchmarks, peer-reviewed | Zero-shot benchmark over 18 heterogeneous datasets; BM25 is a strong baseline; dense models trained on one domain transfer unevenly | 18 datasets across diverse IR tasks; nDCG@10 | No personal notes; predominantly English | Shows that results depend on domain; supports lexical search as baseline |
| 8 | Qu, Tu, Bao (2024), Semantic chunking [8] | arXiv preprint | Evaluates semantic chunking vs. fixed-size chunking across document retrieval, evidence retrieval, and RAG generation; finds semantic chunking does not consistently justify its computational overhead | Standard RAG and retrieval benchmarks | General documents rather than short personal notes | Informs the chunking strategy decision (fixed-size baseline vs. semantic splitting) |
| 9 | Wang et al. (2024), Multilingual E5 [9] | arXiv technical report | Introduces multilingual E5 embedding models (`small`, `base`, `large`, `instruct`) trained with contrastive pre-training and supervised fine-tuning | MTEB, MIRACL (16+ languages including Russian), and bitext mining (100+ languages) | General web/Wikipedia text; no personal notes | Candidate multilingual model for Russian-language comparison |
| 10 | Pan, Wang, Li (2023), Survey of VDBMS [10] | arXiv survey | Categorises vector database management systems into native vs. extended systems; analyses hybrid relational+vector queries and indexing | Comprehensive literature survey | Broad VDBMS taxonomy rather than focused PostgreSQL/`pgvector` evaluation | Context for choosing `pgvector` over dedicated vector databases |
| 11 | Manning, Raghavan, Schütze (2008), Introduction to IR [11] | Textbook | Standard definitions of precision, recall, ranking, and IR evaluation | Reference textbook | Not an empirical study | Formal definitions of `Precision@K`, `Recall@K`, and `MRR` |
| 12 | pgvector Contributors [12] | Open-source documentation | Index types (`HNSW`, `IVFFlat`), vector storage, and cosine/L2 distance operators in PostgreSQL | Technical documentation | Not peer-reviewed | Technical basis of the PostgreSQL dense retrieval implementation |
| 13 | Reimers & Gurevych (2020), Multilingual Sentence Embeddings [13] | EMNLP, peer-reviewed | Extends English sentence embeddings to 50+ languages (including Russian) via multilingual knowledge distillation | Multilingual STS and cross-lingual retrieval benchmarks | Sentence-level benchmarks rather than informal personal notes | Directly motivates **H2** (multilingual vs. English-only model on Russian notes) |
| 14 | Khattab & Zaharia (2020), ColBERT [14] | ACM SIGIR, peer-reviewed | Late-interaction token-level matching bridges dense and lexical retrieval with much lower latency than cross-encoders | MS MARCO and TREC CAR | Higher storage footprint per token; outside single-vector `pgvector` MVP | Theoretical contrast and future-work alternative beyond single-vector dense search and RRF |
| 15 | Lewis et al. (2020), RAG [15] | NeurIPS, peer-reviewed | Combines dense passage retrieval with seq2seq generation for knowledge-intensive NLP tasks | Open-domain QA and fact verification benchmarks | Evaluates end-to-end generation rather than isolated personal-note retrieval | Frames the broader PKB ecosystem and justifies separating retrieval evaluation from answer generation |

**Source count check:**
- **Total sources:** 15 (requirement: ≥ 12)
- **Peer-reviewed / scientific publications:** 10 — `[1]`, `[2]`, `[3]`, `[4]`, `[5]`, `[6]`, `[7]`, `[13]`, `[14]`, `[15]` (requirement: ≥ 8)

## 4. Themes from the Sources

**Dense retrieval outperforms keyword search on open-domain question answering ([1]).** The reported gain is measured on Wikipedia passages and questions with supervised training. It does not transfer automatically to other domains.

**Outside the training domain, lexical search remains a strong baseline ([3], [7]).** BEIR demonstrates that BM25 performs competitively across heterogeneous datasets, while dense models trained on one domain transfer unevenly. This is the main reason to keep PostgreSQL full-text search as the sparse strategy and baseline.

**Fusion is a simple default, but tuning is an open question ([2], [6]).** RRF needs no training and combines methods by rank (`k = 60`). Bruch et al. report that a tuned weighted combination can outperform RRF when labelled tuning data is available. Our study keeps RRF untuned so the comparison stays fair across strategies, while documenting tuned score fusion and late interaction ([14]) as future extensions.

**Multilingual embeddings and chunking affect retrieval quality ([4], [8], [9], [13]).** Multilingual distillation ([13]) and multilingual contrastive models ([9]) substantially improve non-English retrieval compared to English-only baselines ([4]). Meanwhile, Qu et al. ([8]) show that complex semantic chunking does not consistently beat simpler fixed-size chunking, justifying a lightweight chunking baseline for short personal notes.

**The gap.** The reviewed sources evaluate retrieval mainly on encyclopedic, news, and web text, predominantly in English. None of the reviewed works compares sparse, dense, and hybrid retrieval inside a single PostgreSQL/`pgvector` deployment on informal Russian-language personal notes with a shared corpus and shared relevance judgements.

## 5. Hypotheses and Falsification Conditions

- **H1.** On short personal notes, the hybrid strategy (RRF) gives higher `MRR` than either sparse or dense alone. *Rejected* if the hybrid does not exceed the best single strategy on `MRR` on the labelled set.
- **H2.** A multilingual model gives higher `Recall@K` than an English-only model on Russian notes. *Rejected* if the English-only model's `Recall@K` is equal to or higher than the multilingual model's on the same queries.
- **H3.** Queries that paraphrase a note without shared keywords favour the dense strategy; queries with exact rare terms favour the sparse strategy. *Rejected* if, on the paraphrase subset, the dense strategy does not have higher `Precision@K` than the sparse one, or if, on the exact-term subset, the sparse strategy does not have higher `Precision@K` than the dense one.

Each condition is evaluated with the paired statistical test defined in `docs/scope.md` and `docs/verification_plan.md` (two-sided Wilcoxon signed-rank test, `α = 0.05`), not only by comparing means.

## 6. Search Scope & Query Keywords

The literature search covered ACL Anthology, ACM DL, IEEE Xplore, NeurIPS Proceedings, and arXiv using the following keyword combinations:
- `"hybrid search" "personal notes" retrieval evaluation`
- `"personal knowledge base" retrieval BM25 dense`
- `"reciprocal rank fusion" evaluation sparse dense`
- `Russian language retrieval evaluation embeddings`
- `"note retrieval" OR "notes search" semantic keyword comparison`

No controlled benchmark comparing PostgreSQL FTS, `pgvector` HNSW dense retrieval, and RRF hybrid search on Russian-language personal notes was found in these venues.

## 7. References (IEEE Style)

[1] V. Karpukhin, B. Oguz, S. Min, P. Lewis, L. Wu, S. Edunov, D. Chen, and W.-T. Yih, "Dense passage retrieval for open-domain question answering," in *Proc. 2020 Conf. Empirical Methods Natural Lang. Process. (EMNLP)*, Online, 2020, pp. 6769–6781, doi: 10.18653/v1/2020.emnlp-main.550.

[2] G. V. Cormack, C. L. A. Clarke, and S. Büttcher, "Reciprocal rank fusion outperforms Condorcet and individual rank learning methods," in *Proc. 32nd Int. ACM SIGIR Conf. Res. Develop. Inf. Retrieval (SIGIR '09)*, New York, NY, USA, 2009, pp. 758–759, doi: 10.1145/1571941.1572114.

[3] S. Robertson and H. Zaragoza, "The probabilistic relevance framework: BM25 and beyond," *Found. Trends Inf. Retrieval*, vol. 3, no. 4, pp. 333–389, 2009, doi: 10.1561/1500000019.

[4] N. Reimers and I. Gurevych, "Sentence-BERT: Sentence embeddings using Siamese BERT-networks," in *Proc. 2019 Conf. Empirical Methods Natural Lang. Process. and 9th Int. Joint Conf. Natural Lang. Process. (EMNLP-IJCNLP)*, Hong Kong, China, 2019, pp. 3982–3992, doi: 10.18653/v1/D19-1410.

[5] Yu. A. Malkov and D. A. Yashunin, "Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs," *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 42, no. 4, pp. 824–836, Apr. 2020, doi: 10.1109/TPAMI.2018.2889473.

[6] S. Bruch, S. Gai, and A. Ingber, "An analysis of fusion functions for hybrid retrieval," *ACM Trans. Inf. Syst.*, vol. 42, no. 1, Art. no. 20, pp. 1–35, 2024, doi: 10.1145/3596512.

[7] N. Thakur, N. Reimers, A. Rücklé, A. Srivastava, and I. Gurevych, "BEIR: A heterogeneous benchmark for zero-shot evaluation of information retrieval models," in *Proc. Neural Inf. Process. Syst. (NeurIPS) Datasets and Benchmarks Track*, 2021. [Online]. Available: https://arxiv.org/abs/2104.08663

[8] R. Qu, R. Tu, and F. S. Bao, "Is semantic chunking worth the computational cost?" *arXiv preprint arXiv:2410.13070*, 2024. [Online]. Available: https://arxiv.org/abs/2410.13070

[9] L. Wang, N. Yang, X. Huang, L. Yang, R. Majumder, and F. Wei, "Multilingual E5 text embeddings: A technical report," *arXiv preprint arXiv:2402.05672*, 2024. [Online]. Available: https://arxiv.org/abs/2402.05672

[10] J. J. Pan, J. Wang, and G. Li, "Survey of vector database management systems," *arXiv preprint arXiv:2310.14021*, 2023. [Online]. Available: https://arxiv.org/abs/2310.14021

[11] C. D. Manning, P. Raghavan, and H. Schütze, *Introduction to Information Retrieval*. Cambridge, U.K.: Cambridge Univ. Press, 2008. [Online]. Available: https://nlp.stanford.edu/IR-book/

[12] pgvector Contributors, "pgvector: Open-source vector similarity search for PostgreSQL," GitHub Documentation. [Online]. Available: https://github.com/pgvector/pgvector

[13] N. Reimers and I. Gurevych, "Making monolingual sentence embeddings multilingual using knowledge distillation," in *Proc. 2020 Conf. Empirical Methods Natural Lang. Process. (EMNLP)*, Online, 2020, pp. 4512–4525, doi: 10.18653/v1/2020.emnlp-main.365.

[14] O. Khattab and M. Zaharia, "ColBERT: Efficient and effective passage search via contextualized late interaction over BERT," in *Proc. 43rd Int. ACM SIGIR Conf. Res. Develop. Inf. Retrieval (SIGIR '20)*, New York, NY, USA, 2020, pp. 39–48, doi: 10.1145/3397271.3401075.

[15] P. Lewis *et al.*, "Retrieval-augmented generation for knowledge-intensive NLP tasks," in *Adv. Neural Inf. Process. Syst. (NeurIPS)*, vol. 33, 2020, pp. 9459–9474. [Online]. Available: https://arxiv.org/abs/2005.11401
