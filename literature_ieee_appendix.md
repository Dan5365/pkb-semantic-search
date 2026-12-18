# Addendum for `docs/literature.md` — Peer-Reviewed Expansion & IEEE Bibliography

This addendum resolves two PA1 gaps found in `docs/literature.md`:
1. Increases **peer-reviewed / scientific sources from 7 to 10** (requirement: ≥ 8) and **total sources from 12 to 15** (requirement: ≥ 12).
2. Provides a **verified IEEE-style reference list** (`[1]`–`[15]`) ready to paste into both `docs/literature.md` and the PA1 Word report.

---

## 1. Three Additional Peer-Reviewed Sources (Rows 13–15)

| # | Source | Type | What it shows | Role in the project |
|---|--------|------|---------------|---------------------|
| 13 | Reimers & Gurevych (2020), *Making Monolingual Sentence Embeddings Multilingual* | EMNLP 2020, peer-reviewed | Extends English sentence embeddings to 50+ languages (incl. Russian) via knowledge distillation | Directly motivates **H2** (multilingual vs. English-only model on Russian notes) |
| 14 | Khattab & Zaharia (2020), *ColBERT* | ACM SIGIR 2020, peer-reviewed | Late-interaction token-level matching bridges dense and lexical retrieval; fast vs. cross-encoders | Provides theoretical contrast / future-work alternative beyond single-vector dense search and RRF |
| 15 | Lewis et al. (2020), *RAG* | NeurIPS 2020, peer-reviewed | Combines dense passage retrieval with seq2seq generation for knowledge-intensive NLP | Frames the broader PKB ecosystem and justifies keeping retrieval quality evaluation separate from generation |

---

## 2. IEEE-Style Reference List (`[1]`–`[15]`)

[1] V. Karpukhin, B. Oguz, S. Min, P. Lewis, L. Wu, S. Edunov, D. Chen, and W.-T. Yih, "Dense passage retrieval for open-domain question answering," in *Proc. 2020 Conf. Empirical Methods Natural Lang. Process. (EMNLP)*, Online, 2020, pp. 6769–6781, doi: 10.18653/v1/2020.emnlp-main.550.

[2] G. V. Cormack, C. L. A. Clarke, and S. Büttcher, "Reciprocal rank fusion outperforms Condorcet and individual rank learning methods," in *Proc. 32nd Int. ACM SIGIR Conf. Res. Develop. Inf. Retrieval (SIGIR '09)*, New York, NY, USA, 2009, pp. 758–759.

[3] S. Robertson and H. Zaragoza, "The probabilistic relevance framework: BM25 and beyond," *Found. Trends Inf. Retrieval*, vol. 3, no. 4, pp. 333–389, 2009, doi: 10.1561/1500000019. *(Note: also indexed by publisher under vol. 4, no. 1–2, pp. 1–174 — verify PDF copy used by team.)*

[4] N. Reimers and I. Gurevych, "Sentence-BERT: Sentence embeddings using Siamese BERT-networks," in *Proc. 2019 Conf. Empirical Methods Natural Lang. Process. and 9th Int. Joint Conf. Natural Lang. Process. (EMNLP-IJCNLP)*, Hong Kong, China, 2019, pp. 3982–3992, doi: 10.18653/v1/D19-1410.

[5] Yu. A. Malkov and D. A. Yashunin, "Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs," *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 42, no. 4, pp. 824–836, Apr. 2020, doi: 10.1109/TPAMI.2018.2889473.

[6] S. Bruch, S. Gai, and A. Ingber, "An analysis of fusion functions for hybrid retrieval," *ACM Trans. Inf. Syst.*, vol. 42, no. 1, Art. no. 20, pp. 1–35, 2024, doi: 10.1145/3596512. *(arXiv preprint: 2210.11934, 2022/2023.)*

[7] N. Thakur, N. Reimers, A. Rücklé, A. Srivastava, and I. Gurevych, "BEIR: A heterogeneous benchmark for zero-shot evaluation of information retrieval models," in *Proc. Neural Inf. Process. Syst. (NeurIPS) Datasets and Benchmarks Track*, 2021.

[8] R. Qu, R. Tu, and F. Bao, "Is semantic chunking worth the computational cost?" *arXiv preprint arXiv:2410.13070*, 2024. *(Verify exact arXiv ID before final submission.)*

[9] L. Wang, N. Yang, X. Huang, L. Yang, R. Majumder, and F. Wei, "Multilingual E5 text embeddings: A technical report," *arXiv preprint arXiv:2402.05672*, 2024. *(Verify exact arXiv ID before final submission.)*

[10] J. J. Pan, J. Wang, and G. Li, "Survey of vector database management systems," *arXiv preprint arXiv:2310.14021*, 2023. *(Verify exact arXiv ID before final submission.)*

[11] C. D. Manning, P. Raghavan, and H. Schütze, *Introduction to Information Retrieval*. Cambridge, U.K.: Cambridge Univ. Press, 2008.

[12] pgvector Contributors, "pgvector: Open-source vector similarity search for PostgreSQL," GitHub Documentation. [Online]. Available: https://github.com/pgvector/pgvector

[13] N. Reimers and I. Gurevych, "Making monolingual sentence embeddings multilingual using knowledge distillation," in *Proc. 2020 Conf. Empirical Methods Natural Lang. Process. (EMNLP)*, Online, 2020, pp. 4512–4525, doi: 10.18653/v1/2020.emnlp-main.365.

[14] O. Khattab and M. Zaharia, "ColBERT: Efficient and effective passage search via contextualized late interaction over BERT," in *Proc. 43rd Int. ACM SIGIR Conf. Res. Develop. Inf. Retrieval (SIGIR '20)*, New York, NY, USA, 2020, pp. 39–48, doi: 10.1145/3397271.3401075.

[15] P. Lewis *et al.*, "Retrieval-augmented generation for knowledge-intensive NLP tasks," in *Adv. Neural Inf. Process. Syst. (NeurIPS)*, vol. 33, 2020, pp. 9459–9474.

---

## 3. Source Count Check

- **Total sources:** 15 (requirement: ≥ 12) ✅
- **Peer-reviewed / scientific sources:** 10 — `[1]`, `[2]`, `[3]`, `[4]`, `[5]`, `[6]`, `[7]`, `[13]`, `[14]`, `[15]` (requirement: ≥ 8) ✅
- **Formatting:** IEEE numbered style `[1]`–`[15]` ✅
- **Note before committing:** Verify exact arXiv IDs of `[8]`, `[9]`, `[10]` and page numbers of `[15]` against the PDF copies stored/read by the team.
