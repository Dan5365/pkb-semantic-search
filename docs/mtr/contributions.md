# Individual contributions

Three kinds of evidence are kept apart here: who is responsible for an area (README, PA2 plan), who is assigned in YouTrack, and which account made the Git commits. Only the last one says anything about authorship, and only for the account.

| Member | Assigned area | Git evidence | To confirm by the member |
|---|---|---|---|
| Daniyal Adilbekuly | Database, Notes API, Search API, FTS, RRF | PA1 documents and later documentation edits under the Danmur account | Own part in `services/`, which was committed from another account |
| Daniyal Tapishev | Embeddings, chunking, React interface | PR #2 (merge 5a5202d): interface prototype, commits 08b820a and 1ca8d2f. PR #7: final review changes in the interface, search results, dataset check, report and demo (danial-31 account) | Prototype authorship confirmed by the member on 24 December 2026 |
| Marat Yerkanat | Corpus, annotation, metrics, benchmark, compare API | PKB-14: e0f2f8b, PR #1. PKB-15: PR #3. PKB-31: 0ed21bb, 9d39300, PR #4. PA2: 046e775, 773fbb2, PR #5. MTR: 7a306a4, PR #6 (accounts Yerkanat and erooohaaa, same commit email) | Which parts of the shared PA2 and MTR commits other members wrote |

All of `services/` and `frontend/` entered the repository in commits 773fbb2 and 7a306a4 from the erooohaaa account. The repository contains no separate record of who wrote which part. The team must state this itself before submission. No attribution is guessed here.

## Daniyal Tapishev: summary

- **Interface prototype (PR #2).** Made by Daniyal Tapishev: four HTML pages (index, search, strategy, comparison) and a README in `docs/prototype/`. The author field of commits 08b820a and 1ca8d2f is a placeholder ("ТвоеИмя"). The Git log on Daniyal Tapishev's computer shows that both were committed and pushed from it on 22 October 2026.
- **PR #7.** Requested by Daniyal Tapishev, prepared with AI assistance and submitted from the danial-31 account: fixes to the short note page, the text shown in search results and the dataset check, plus updates of the report and the demo script. The changes are listed below.
- **Tracker.** PKB-9, 11, 12, 13, 21, 22, 23, 29, 30 and 37 are assigned to Daniyal Tapishev and closed. PKB-40 is open.
- **New interface.** Choice of the concept and visual style of the star map interface ("Небо заметок"). It is not part of PR #7 and is planned as a separate pull request.

AI assistance in PR #7 is described in the AI Use Statement of the MTR report and in [ai-log.md](../ai-log.md). The new interface was also built with AI assistance, which its own pull request will record.

## Final review change (branch `feature/mtr-final-review`)

Requested by Daniyal Tapishev in his area and prepared with AI assistance, see the AI Use Statement of the MTR report and [ai-log.md](../ai-log.md). Daniyal Tapishev's review of the diff and the approval of another team member are pending.

| Change | Files |
|---|---|
| Short notes start at the top of the page instead of the middle | `frontend/src/style.css`, `tests/browser_mtr.py` |
| Semantic results show the original text with capitals and "й"; vectors are unchanged | `services/search.py`, `tests/test_mtr.py` |
| The dataset passes its hash check in a fresh clone on any system | `.gitattributes` |
| Report, tracker data, demo script and AI disclosure updated | `docs/`, `reports/build_mtr.py` |

## Tracker assignments as of 24 December 2026

| Member (YouTrack account) | Done | Open or In Progress |
|---|---|---|
| Daniyal Adilbekuly (Daniyal A) | PKB-1–8, 16, 18, 19, 20, 27, 28, 34, 36 | PKB-38 (In Progress), PKB-39, 41, 43 |
| Daniyal Tapishev (daniar.t3009) | PKB-9, 11, 12, 13, 21, 22, 23, 29, 30, 37 | PKB-40 |
| Marat Yerkanat (maratyerkanat) | PKB-14, 15, 24, 25, 26, 33, 35 | PKB-31 (In Progress), PKB-32, 42 |

Logged hours are not available for anyone. Details: [tracker snapshot](evidence/youtrack_snapshot.md). Pull requests: https://github.com/Dan5365/pkb-semantic-search/pulls?q=is%3Apr. Tracker: https://pkb-team.youtrack.cloud/projects/PKB.
