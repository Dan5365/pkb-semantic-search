# Requirements specification

Baseline: revised Pre-defense 1 report, section 6. IDs are normalized to two digits. Single-user local Russian text notes, three search strategies, offline evaluation. Cloud inference, RAG, multi-tenancy, mobile and fine-tuning are outside scope. All thresholds require supervisor confirmation.

| ID | Description | Priority | Acceptance criterion | Component | Test | Method | Status |
|---|---|---|---|---|---|---|---|
| FR-01 | Create a text note | Must | Valid UTF-8 note receives stable ID and is searchable after indexing | Database / ingestion | TC-01 | Integration | Pilot ingestion coded; CRUD pending |
| FR-02 | Edit and delete notes consistently | Must | Updates replace stale vectors; deletion removes note from all rankings; failure preserves prior version | Notes API / database | TC-02 | Integration | Planned |
| FR-03 | Produce deterministic chunks | Must | Same input and manifest yield identical boundaries and IDs; token lengths fit model | Embedding / ingestion | TC-03 | Unit + integration | Pilot coded |
| FR-04 | Maintain local embeddings | Must | Model ID, revision, dimensions and corpus version recorded; incompatible vectors rejected | Embedding / database | TC-04 | Integration | Pilot coded |
| FR-05 | Implement sparse, dense and hybrid retrieval | Must | Known fixtures match FTS, cosine and RRF order; unique note IDs before fusion | Search engine | TC-05 | Unit + integration | RRF tested; DB pending |
| FR-06 | Support offline annotation and evaluation | Must | Export per-query metrics; reject missing labels, leakage and configuration drift | Evaluation | TC-06 | Unit + integration | Validator tested; benchmark coded |
| FR-07 | Expose traceable note results | Should | Each result shows rank, title, excerpt and source note link; IDs in details | API / frontend | TC-07 | UX walkthrough | API fields coded; links planned |
| FR-08 | Search with selected strategy | Must | POST /search accepts query and k; returns up to k unique ranked notes; invalid input 400 | Search API | TC-08 | API test | Coded |
| FR-09 | Compare all three strategies | Must | Same query, corpus, k and filters; returned_count reflects actual list | Comparison API | TC-09 | API + integration | Coded |
| NFR-01 | Responsive local retrieval | Must | Proposed p95 search ≤2 s, compare ≤5 s, encoding ≤0.75 s on reference workload | API / embedding / database | TC-10 | Performance | Proposed |
| NFR-02 | Reproducible experiments | Must | Freeze hashes, split, versions, revisions, chunking, seeds and index settings; second member repeats | Evaluation | TC-11 | Reproduction | Partial |
| NFR-03 | Explicit failure and fallback | Must | Embedding outage yields degraded sparse fallback; DB outage 503; degraded trials excluded | Search API | TC-12 | Fault injection | Coded |
| NFR-04 | Local inference | Must | Run with network disabled after model setup; no external inference requests | Embedding | TC-13 | Offline integration | Pending |
| NFR-05 | Input validation | Must | Reject blank, >500 chars, unsupported strategy, invalid k or token overflow | API | TC-14 | API test | Coded |
| NFR-06 | Dependency health | Must | GET /health reports DB, embedder, index; 503 when DB unavailable | API | TC-15 | Integration | Coded |
| NFR-07 | Bounded resource use | Must | Record memory, encoding/build duration and index size; no OOM on 16 GB machine | Deployment | TC-16 | Performance | Planned |
| NFR-08 | Understandable interface states | Should | Keyboard access and visible loading, empty, fallback and error states | Frontend | TC-17 | UX walkthrough | Prototype; implementation pending |
| NFR-09 | Protect personal data | Must | Public Git contains synthetic fixture and anonymized summaries only; credentials external | Repository / evaluation | TC-18 | Review | private_data ignored |
