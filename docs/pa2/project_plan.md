# Ten-week project plan

Proposed baseline after PA2/design review; calendar dates must follow Moodle. Shared tasks split evenly. Hours are person-hours, not completed work.

| ID | Task | Priority | Owner | Hours | Dependencies | Deliverable | Acceptance | Week | Milestone |
|---|---|---|---|---:|---|---|---|---:|---|
| P01 | Confirm SRS, user evidence and thresholds | Must | All | 18 | PA1 | Reviewed SRS and protocol | Supervisor confirmation recorded | 1 | M1 |
| P02 | Database schema and retrieval PoC integration | Must | Adilbekuly | 22 | P01 | Real FTS/cosine/RRF | TC-05 and real output | 2 | M2 |
| P03 | Local embeddings and chunking | Must | Tapishev | 20 | P01 | Embedding manifest | TC-03/04/13 | 2 | M2 |
| P04 | Pilot validation and annotation workflow | Must | Yerkanat | 22 | P01 | Validated data, review forms | TC-06 | 2 | M2 |
| P05 | Notes CRUD and failure handling | Must | Adilbekuly | 24 | P02,P03 | Notes and health API | TC-01/02/12/15 | 3 | M2 |
| P06 | React search and compare interface | Must | Tapishev | 24 | P02 | Main screens | TC-07/17 | 4 | M3 |
| P07 | Independent consented data labels | Must | Yerkanat | 32 | P04 | Frozen labels | Double-review and adjudication | 4 | M3 |
| P08 | Development model and chunk experiments | Must | Tapishev | 24 | P03,P07 | Model selection | Record all candidates | 5 | M4 |
| P09 | Benchmark and HNSW audit | Must | Adilbekuly | 20 | P02,P08 | ANN audit | Recall gate and timings | 6 | M4 |
| P10 | Freeze protocol and evaluation tools | Must | Yerkanat | 20 | P07,P08 | Frozen manifest | TC-11 | 6 | M4 |
| P11 | Held-out evaluation and statistics | Must | Yerkanat | 24 | P10 | Raw metrics and intervals | One final run, documented hypotheses | 7 | M5 |
| P12 | Performance and resource tests | Must | Adilbekuly | 20 | P09 | Timing results | TC-10/16 | 8 | M5 |
| P13 | UX and integration fixes | Should | Tapishev | 18 | P06,P11 | Reviewed UI | Acceptance walkthrough | 8 | M5 |
| P14 | Documentation and reproduction | Must | All | 30 | P11,P12,P13 | Final draft, repeat run | Cross-review and reproducibility | 9 | M6 |
| P15 | Final defense preparation | Must | All | 18 | P14 | Demonstration | Each member explains work | 10 | M6 |

Total: 336 person-hours. Allocation (including 22 hours per member for shared tasks): Daniyal Adilbekuly 108 h, Daniyal Tapishev 108 h, Marat Yerkanat 120 h. Weekly sprint goals are the tasks assigned to each week above. Each sprint closes with tests/evidence and another member's review. Owners record actual effort in YouTrack after access is confirmed.
