# Live demonstration (5–10 minutes)

1. **0:00–1:00** Start the dedicated database and API using README Windows commands. Open `http://127.0.0.1:8002/health`. Expected: database, embedding service and index ready.
2. **1:00–2:00** Show dataset validation and the pilot import command. The seeded demo has 120 notes and 120 chunks. Reimport replaces the dedicated demo corpus; do this before the demo if needed.
3. **2:00–3:00** Open `http://127.0.0.1:8002/`; Notes lists the imported notes. Open one and show title and original body.
4. **3:00–4:30** Search for `индексы PostgreSQL` at K=5. Run sparse, dense and hybrid separately. Explain score type and that rank is comparable across strategies.
5. **4:30–5:30** Click Сравнение, repeat the query. Show three real lists and open a source note by title.
6. **5:30–6:30** Create a temporary note in the Notes screen, search for a distinctive term, edit and delete it. This changes corpus version; restore the pilot with import before benchmarking again.
7. **6:30–7:30** Open `/docs`, show notes/search/compare endpoints and actual health. Show pilot_dev.json and explain provisional labels and development-only results.
8. **7:30–8:30** Run pytest against dedicated `pkb_mtr_test` after cached model setup. Show saved real output when live run time is limited.
9. **8:30–9:30** Show progress calculation 112/336, actual 30-card YouTrack snapshot, issue assignments and updated risk register. Explain why actual sprint velocity and cost variance still require closure history and work logs.

Never show private notes or input credentials in screenshots. Each member should rehearse their part and verify the exact submitted commit after review.
