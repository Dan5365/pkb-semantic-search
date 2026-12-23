# MTR API contract

PA2 search requests and response fields are preserved. See `docs/pa2/api_examples.md`. The current API adds note lifecycle endpoints. Actual comparison response is saved in `evidence/comparison_response.json`. Interactive OpenAPI is `/docs`.

| Endpoint | Body | Success | Failure |
|---|---|---|---|
| GET /health | none | 200 dependency status | 503 database unavailable |
| GET /notes | none | 200 list | 503 |
| POST /notes | title, body | 201 note | 400 invalid, 503 unavailable |
| GET /notes/{id} | none | 200 note | 404, 503 |
| PUT /notes/{id} | title, body, optional revision | 200 updated note | 400, 404, 409 stale revision, 503 |
| DELETE /notes/{id} | none | 204 | 404, 503 |
| POST /search | query, strategy, k | 200 ranked list | 400, 503 |
| POST /search/compare | query, k | 200 three lists in one snapshot | 400, 503 |

Note output contains note_id, title, body, created_at, updated_at, revision. Title/body must be nonblank and at most 300/50,000 characters. Example create payload: `{"title":"PostgreSQL indexes","body":"GIN supports lexical search."}`. Update uses the revision read from the source note to prevent stale client updates. All chunk and note changes and the corpus version change commit atomically. Invalid embeddings or unavailable model prevent publishing a partially indexed change. Query validation retains PA2 500-character cap, k=1–50, and token maximum for embedding inference. Sparse fallback carries explicit degraded status, and benchmark refuses it.
