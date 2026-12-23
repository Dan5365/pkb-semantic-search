# Project Charter — PKB Semantic Search

**Project Title:** Development of a Semantic Search Module for a Personal Knowledge Base Based on PostgreSQL/pgvector with an Investigation into Search Strategy Effectiveness  
**Repository:** [Dan5365/pkb-semantic-search](https://github.com/Dan5365/pkb-semantic-search)  
**Issue Tracker:** [YouTrack — PKB Project](https://pkb-team.youtrack.cloud/projects/PKB)  
**Institution:** Astana IT University, School of Software Engineering  
**Academic Group:** SE-2407  
**Supervisor:** Aitmukhanbetova Elvira Aitmukhanbetkyzy, Senior Lecturer  
**Milestone:** PA1 (Problem Definition and Related Work)  
**Date:** October 2026 (Updated December 2026)

---

## 1. Purpose and Background

Personal knowledge bases accumulate large collections of unstructured notes. Standard keyword search matches exact lexical tokens only and misses notes when users recall a concept rather than the exact phrasing. This project builds and evaluates a self-contained semantic and hybrid search module using a single PostgreSQL instance with `pgvector`, comparing sparse (PostgreSQL FTS/BM25-style), dense (vector similarity via HNSW), and hybrid (Reciprocal Rank Fusion, `k = 60`) strategies on a labeled corpus of Russian-language personal notes.

**Prior-Work Snapshot:** Greenfield project initiated in Week 1 with no pre-existing codebase or prior production system; all documentation, database schemas, services, datasets, and evaluation scripts are created within the Capstone course.

## 2. Project Objectives

1. Conduct a literature review (15 sources, 10 peer-reviewed, IEEE format) and compare 4 existing note-search systems across 8 criteria.
2. Justify 3 core architectural decisions with 2–3 alternatives each (`pgvector`, `HNSW`, `RRF`).
3. Select and compare pretrained embedding models (baseline `all-MiniLM-L6-v2` vs. multilingual candidate) and chunking strategy for Russian-language notes.
4. Implement PostgreSQL + `pgvector` schema, FastAPI backend (`search-engine`, `embedding-service`), and React/Vite comparison UI.
5. Evaluate all three strategies on a labeled dataset using `Precision@K`, `Recall@K`, `MRR` / `MRR@10`, and latency (`p50`, `p95`).

## 3. Team Roles and Responsibilities

| Member | Group | Primary Role | PA1 Contributions |
| :--- | :--- | :--- | :--- |
| Adilbekuly Daniyal | SE-2407 | Backend & Database Architecture | `README.md`, `docs/literature.md`, `docs/comparison_technologies.md`, `docs/proposal.md`, PostgreSQL/`pgvector` design |
| Tapishev Daniyal Beldekhanuly | SE-2407 | ML Integration & Frontend | `docs/embedding_model.md`, `docs/survey.md`, UI prototype (`docs/prototype/`), embedding pipeline |
| Marat Erkanat Oskaruly | SE-2407 | Data Engineering, QA & Evaluation | `docs/existing_systems_comparison.md`, `docs/verification_plan.md`, evaluation dataset & metrics |

## 4. Key Milestones

| Phase | Target Window | Deliverable / Gate |
| :--- | :--- | :--- |
| PA1 — Problem Definition & Related Work | Week 2 | Repo documentation, Word report, oral defense, Git tag `pa1` |
| MVP Backend & Embedding Service | Pre-defense 1 | PostgreSQL + `pgvector` schema, 3 search strategies, FastAPI endpoints |
| UI & Experimentation | Pre-defense 2 | Comparison frontend, labeled corpus (≥100 notes, 60 queries), metrics run |
| Final Defense | Final week | Thesis report, reproducibility package (Docker Compose), defense slides |

## 5. High-Level Constraints and Risks

- **Schedule:** Fixed university defense deadlines; scope strictly capped at single-user text notes.
- **Data Quality:** Manual binary relevance labeling introduces subjectivity; mitigated via dual-annotator agreement (`docs/verification_plan.md`).
- **Model Dependence:** Experimental conclusions apply to the selected pretrained models and Russian-language note corpus.
- **Hardware:** Local CPU/single-GPU inference; no fine-tuning of custom embedding models in scope.

## 6. Stakeholder & Problem Validation

- **Primary Users:** Students, researchers, and knowledge workers maintaining personal note collections.
- **Validation Evidence:** Google Form survey (`docs/survey.md`, `n = 8`, 11 questions) confirming that 6 of 8 respondents (75%) sometimes or rarely fail to locate an existing note, and 5 of 8 (62.5%) rate semantic search as very or somewhat useful.

## 7. Governance and Change Control

- Task tracking is maintained in YouTrack (`PKB` board).
- All documentation and code changes enter `main` via pull requests reviewed by at least one teammate.
- Scope changes require unanimous team agreement and supervisor notification.
- AI tool usage is logged transparently in `docs/ai-log.md`.
