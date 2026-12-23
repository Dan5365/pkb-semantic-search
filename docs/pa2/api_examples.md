# PA2 PoC API examples

These examples are illustrative contract examples. Real responses must be captured from the PostgreSQL-backed service after integration. Interactive OpenAPI is available at `http://127.0.0.1:8002/docs`.

## POST /search

```json
{"query":"где я писал про индексы postgres", "strategy":"hybrid", "k":5}
```

```json
{
  "requested_strategy":"hybrid",
  "effective_strategy":"hybrid",
  "requested_k":5,
  "returned_count":1,
  "status":"ok",
  "score_type":"rrf",
  "corpus_version":"illustrative-manifest-hash",
  "model":"illustrative-model-revision",
  "index":"exact",
  "results":[{"rank":1,"note_id":"N001","chunk_id":null,"title":"Index tuning","excerpt":"Illustrative note excerpt","score":0.03278688524590164}]
}
```

Score types: `ts_rank_cd`, `cosine_similarity`, `rrf`. Lists contain unique note IDs. A sparse result may have a null chunk ID because it is retrieved at note level. A valid empty response has `returned_count: 0` and `results: []`.

## POST /search/compare

```json
{"query":"где я писал про индексы postgres", "k":5}
```

Response shape: `{"corpus_version":"...","strategies":{"sparse":{...},"dense":{...},"hybrid":{...}}}`. Each strategy entry follows the full single-search response schema above. The same transaction supplies all lists.

## GET /health

```json
{"status":"ok","database":"ok","embedding_service":"ok","index":"ready"}
```

Invalid body: HTTP 400 with `error: invalid_request` and a message. Token overflow: HTTP 400 with `detail`. If the model is unavailable, a dense/hybrid response may have `status: degraded`, `effective_strategy: sparse`, `reason: embedding_service_unavailable` and `fallback: sparse`. Database unavailability returns HTTP 503. The offline evaluation refuses degraded results.
