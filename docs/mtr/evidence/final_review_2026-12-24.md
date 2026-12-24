# Final review run — 24 December 2026

Automated verification run in a Linux container executed during the MTR final review (Daniyal Tapishev). It complements, and does not replace, the team's primary Windows run of 23 December (`environment.md`, `pytest.txt`, `browser.txt`, `pilot_dev.json`).

Environment: PostgreSQL 16.16, pgvector 0.8.2 built from source, database locale C.UTF-8, Python 3.13, Node 22, Google Chrome headless. **Difference from the project setup:** Hugging Face was not reachable, so all-MiniLM-L6-v2 was executed from an ONNX export through a temporary stand-in for `sentence-transformers`. The stand-in is not part of the repository. All 60 rankings of the 23 December benchmark were reproduced with it (see below).

| Check | Result |
|---|---|
| `python -m pytest -q` with the integration database | 16 passed, 0 failed, 1 dependency warning |
| Same suite before the changes, fresh Linux clone | 14 passed, 1 failed: `test_synthetic_dataset`, SHA-256 mismatch |
| `tests/browser_mtr.py` (search, comparison, note, 120-note list, Swagger) | PASS; Swagger UI files were served locally because the CDN was not reachable |
| `tests/browser_mtr.py` with the previous stylesheet | Fails on the new layout assertion, as intended |
| `tests/browser_crud_mtr.py` on the empty test database | PASS |
| Embeddings of all 120 notes before and after the chunking change | Identical (maximum difference 0.0) |

`search.png`, `comparison.png`, `note_detail.png` and `notes.png` were recaptured in this run. `swagger.png` and `pytest_output.png` are from 23 December.

## Database locale changes the lexical results

The benchmark was repeated on the 20 development queries. Held-out queries were not scored.

| Database locale | Sparse MRR@10 | Hybrid MRR@10 | Hybrid P@10 | Hybrid R@10 | Rankings equal to `pilot_dev.json` |
|---|---:|---:|---:|---:|---|
| `C` | 0.6625 | 0.6796 | 0.110 | 0.925 | 60 of 60 |
| `C.UTF-8` | 0.6542 | 0.6746 | 0.105 | 0.875 | 51 of 60 (5 sparse, 4 hybrid differ) |

Dense results are the same in both. With the `C` locale PostgreSQL does not lowercase Cyrillic letters and does not split off the character "…", so capitalised words such as "Проверка" are not reduced to their Russian lexeme. The exact match suggests that the recorded pilot was measured on a database created with the `C` locale. This should be confirmed on the original machine with `SHOW lc_ctype;`.

The published pilot numbers were left unchanged. Before the final evaluation the team should fix one UTF-8 locale, record it in the configuration and repeat the development run.
