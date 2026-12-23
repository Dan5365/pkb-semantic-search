# PA2 gap analysis

Audit baseline: feature/pa2 at 4640bbc, same as local main and live origin/main (git ls-remote). Existing tracked files include PA1 documents, three PlantUML/PNG diagrams, static HTML screens, dataset generator, note validator, annotation generator and synthetic_v1. No tracked service, metrics, splitter, benchmark or test files existed. Untracked private_data was excluded from inspection/publication and added to .gitignore. Existing artifact history is preserved.

| Area | Gap at baseline | PA2 response |
|---|---|---|
| Requirements | Repository requirements older than revised Word | PA2 SRS uses revised 9 FR + 9 NFR |
| Architecture | Three diagrams, no ADRs | Additional views and decision records |
| Search | Planned services only | PostgreSQL/pgvector PoC source and setup |
| Evaluation | Pilot dataset, note validation only | Full qrel/hash/split validation, metrics and API benchmark |
| UX | Static mockups include annotation and BM25 terminology | Align labels and user flow |
| Verification | Existing protocol differs from revised report | Preserve revised thresholds and proposed hypotheses |
| Management | Historical evidence, no current sprint estimates | Proposed 10-week schedule and quantitative risks |

Environment: Python 3.13 available through existing venv with escalated execution. Docker, psql and Java were not found on PATH. PostgreSQL and model integration remain unverified. No experiment results or supervisor approval inferred.
