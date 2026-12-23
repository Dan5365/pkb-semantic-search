# Prioritized backlog

Proposed PA2 local work items; these labels are not YouTrack issue IDs. Detailed hours and dependencies are in project_plan.md.

| Order | Requirement | Priority | Owner | Acceptance |
|---|---|---|---|---|
| 1 | FR-01 | Must | Daniyal Adilbekuly | Valid UTF-8 note receives stable ID and is searchable after indexing |
| 2 | FR-02 | Must | Daniyal Adilbekuly | Updates replace stale vectors; deletion removes note from all rankings; failure preserves prior version |
| 3 | FR-03 | Must | Daniyal Tapishev | Same input and manifest yield identical boundaries and IDs; token lengths fit model |
| 4 | FR-04 | Must | Daniyal Tapishev | Model ID, revision, dimensions and corpus version recorded; incompatible vectors rejected |
| 5 | FR-05 | Must | Daniyal Adilbekuly | Known fixtures match FTS, cosine and RRF order; unique note IDs before fusion |
| 6 | FR-06 | Must | Marat Yerkanat | Export per-query metrics; reject missing labels, leakage and configuration drift |
| 7 | FR-08 | Must | Daniyal Adilbekuly | POST /search accepts query and k; returns up to k unique ranked notes; invalid input 400 |
| 8 | FR-09 | Must | Daniyal Adilbekuly | Same query, corpus, k and filters; returned_count reflects actual list |
| 9 | NFR-01 | Must | Daniyal Adilbekuly | Proposed p95 search ≤2 s, compare ≤5 s, encoding ≤0.75 s on reference workload |
| 10 | NFR-02 | Must | Marat Yerkanat | Freeze hashes, split, versions, revisions, chunking, seeds and index settings; second member repeats |
| 11 | NFR-03 | Must | Daniyal Adilbekuly | Embedding outage yields degraded sparse fallback; DB outage 503; degraded trials excluded |
| 12 | NFR-04 | Must | Daniyal Tapishev | Run with network disabled after model setup; no external inference requests |
| 13 | NFR-05 | Must | Daniyal Adilbekuly | Reject blank, >500 chars, unsupported strategy, invalid k or token overflow |
| 14 | NFR-06 | Must | Daniyal Adilbekuly | GET /health reports DB, embedder, index; 503 when DB unavailable |
| 15 | NFR-07 | Must | Daniyal Adilbekuly | Record memory, encoding/build duration and index size; no OOM on 16 GB machine |
| 16 | NFR-09 | Must | Marat Yerkanat | Public Git contains synthetic fixture and anonymized summaries only; credentials external |
| 17 | FR-07 | Should | Daniyal Adilbekuly | Each result shows rank, title, excerpt and source note link; IDs in details |
| 18 | NFR-08 | Should | Daniyal Tapishev | Keyboard access and visible loading, empty, fallback and error states |
