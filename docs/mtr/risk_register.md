# Updated risk register

P/impact/cost entries are PA2 planning estimates, retained where no review data exists. Score = P/100 × impact. Mitigated means a technical response is demonstrated; Open means unresolved; Closed means the risk event is resolved within the current scope. Owner roles follow PA2.

| ID | Risk | Previous | Current | P % | Impact | Score | Estimated cost | Owner | Mitigation | Contingency |
|---|---|---|---|---:|---:|---:|---|---|---|---|
| R01 | DB/model integration unavailable | Open | Mitigated | 45 | 5 | 2.25 | 12 h | Adilbekuly | Verified PostgreSQL 16.16/pgvector 0.8.2 and offline inference | Portable local setup or approved machine |
| R02 | Weak Russian embedding | Open | Open | 55 | 4 | 2.20 | 16 h | Tapishev | Pilot measures English control; compare multilingual candidates later | Retain lexical baseline |
| R03 | Provisional label bias | Open | Open | 60 | 5 | 3.00 | 32 h | Yerkanat | Hash and split checks; review forms | Limit pilot claims |
| R04 | CPU/RAM limits | Open | Open | 40 | 4 | 1.60 | 16 h | Tapishev | Four threads, 120-note pilot | Reference workload later |
| R05 | Stale or mixed vectors | Open | Mitigated | 30 | 5 | 1.50 | 12 h | Adilbekuly | Transactional note/chunk writes, corpus lock and revision, regression test | Restore verified snapshot |
| R06 | Data exposure | Open | Mitigated | 15 | 5 | 0.75 | 20 h | All | Synthetic-only demo, ignored private_data/runtime, local endpoints | Follow team response procedure |
| R07 | Schedule/contribution gaps | Open | Open | 45 | 4 | 1.80 | 24 h | All | Evidence-weighted completion, confirmed YouTrack assignments and board snapshot | Reconcile open issues and capture sprint/work logs |
| R08 | Equipment/hosting expense | Open | Open | 25 | 3 | 0.75 | 30,000 KZT ceiling proposed | Adilbekuly | Portable local tools available | University workstation |
| R09 | Unapproved research targets | Open | Open | 35 | 4 | 1.40 | 8 h | Yerkanat | Freeze pilot protocol; request final approval | Document amendment |
| R10 | Vite dependency advisory | New | Closed | N/A | N/A | N/A | Actual cost unknown | Tapishev | npm audit identified Vite vulnerability; upgraded to 6.4.6, zero reported vulnerabilities | Re-audit before deployment |
| R11 | Local runtime reproducibility across machines | New | Open | N/A | N/A | N/A | Actual cost unknown | All | Exact versions, portable build and Windows commands recorded | Use Docker Compose on another machine |

Quantitative estimates for new risks require the team's assessment. No revised probability or expense is invented.
