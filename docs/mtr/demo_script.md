# Live demonstration (5–10 minutes)

1. **0:00–1:00** Start the dedicated database and API using README Windows commands. Open `http://127.0.0.1:8002/health`. Expected: database, embedding service and index ready.
2. **1:00–2:00** Show dataset validation and the pilot import command. The seeded demo has 120 notes and 120 chunks. Reimport replaces the dedicated demo corpus; do this before the demo if needed.
3. **2:00–3:00** Open `http://127.0.0.1:8002/`; Notes lists the 120 imported notes. Open one and show title and original body. A short note starts at the top of the page.
4. **3:00–4:30** Search for `индексы PostgreSQL` at K=5. Run sparse, dense and hybrid separately. Explain score type and that rank is comparable across strategies. Expected: N077 and N086 are first and second in all three; sparse returns 2 notes, dense and hybrid return 5. Dense excerpts keep the original capitals and "й".
5. **4:30–5:30** Click Сравнение, repeat the query. Show three real lists and open a source note by title.
6. **5:30–6:30** Create a temporary note in the Notes screen, search for a distinctive term, edit and delete it. This changes corpus version; restore the pilot with import before benchmarking again.
7. **6:30–7:30** Open `/docs`, show notes/search/compare endpoints and actual health. Show pilot_dev.json and explain provisional labels and development-only results.
8. **7:30–8:30** Run pytest against dedicated `pkb_mtr_test` after cached model setup. Expected: 16 passed. Show saved real output when live run time is limited.
9. **8:30–9:30** Show progress calculation 112/336, the YouTrack snapshot of 24 December (41 issues, 33 Done), issue assignments and updated risk register. Explain why sprint velocity and cost variance need sprints and work logs, which the tracker does not have.

Never show private notes or input credentials in screenshots. Each member should rehearse their part and verify the exact submitted commit after review.

## Recorded run, 24 December 2026

Steps 2–8 were executed automatically against a live API and PostgreSQL with 120 notes. Oral parts and timing were not rehearsed. Results and environment differences are in [the final review run](evidence/final_review_2026-12-24.md).

| Step | Observed |
|---|---|
| Health | Database, embedding service and index ready |
| Dataset | 120 notes, 60 queries, hashes verified; 120 chunks indexed |
| Search `индексы PostgreSQL`, K=5 | N077 and N086 first in sparse, dense and hybrid |
| Comparison | Three lists, all with status `ok` |
| Open a note | Original text, content starts at the top |
| Create, search, edit, compare, delete | Passed on the separate empty test database |
| pytest | 16 passed |

To repeat the browser part with the API running (the path is the usual Chrome location on Windows):

```powershell
python tests/browser_mtr.py --browser "C:\Program Files\Google\Chrome\Application\chrome.exe"
```

This command overwrites the screenshots in `docs/mtr/evidence`. Pass `--output` to keep them.
