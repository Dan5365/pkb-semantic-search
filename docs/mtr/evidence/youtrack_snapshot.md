# YouTrack snapshot — 24 December 2026

Source: the PKB project read from a signed-in team account on 24 December 2026, about 19:00 (UTC+5). Nothing in the tracker was changed. Issue-level data: `youtrack_issues.csv`.

| File | Observable evidence |
|---|---|
| youtrack_board_2026-12-24.jpg | Board with 41 uncategorized cards, no sprint selected, empty To Verify column |
| youtrack_issue_list_2026-12-24.jpg | States of the most recent issues, 41 issues in total |
| youtrack_tapishev_2026-12-24.jpg | The 11 issues assigned to daniar.t3009: 10 Done, PKB-40 Open |

| State | Count | Issues |
|---|---:|---|
| Open | 6 | PKB-32, 39, 40, 41, 42, 43 |
| In Progress | 2 | PKB-31, 38 |
| To Verify | 0 | |
| Done | 33 | PKB-1–9, 11–16, 18–30, 33–37 |
| Total | 41 | PKB-10 and PKB-17 do not appear in the list |

## Changes since 23 December

The earlier screenshots showed 30 cards: 5 Open, 10 In Progress, 15 Done. Eleven issues (PKB-33–43) have been added. PKB-18–30 moved to Done, and PKB-33–37 were created and closed. The two Done cards that were outside the earlier screenshots are PKB-3 and PKB-4.

## Closure history

| Resolved (UTC+5) | Issues | Count |
|---|---|---:|
| 21 October 2026 | PKB-1–7, 14 | 8 |
| 22 October 2026 | PKB-9, 11, 12, 13, 16 | 5 |
| 23 October 2026 | PKB-15 | 1 |
| 18 December 2026 | PKB-8 | 1 |
| 23 December 2026 | PKB-18–30, 33–37 | 18 |

Eighteen issues were closed on one day. That date records when the board was brought up to date and does not show when each piece of work was finished, so it must not be read as a delivery rate.

Thirteen closed issues have a due date, 23 October 2026 for all of them. Resolved minus due is −2 days for six issues (PKB-2, 3, 4, 6, 7, 14), −1 day for five (PKB-9, 11, 12, 13, 16), 0 for PKB-15 and +56 days for PKB-8 (supervisor meeting). No issue created after October has a due date.

## Estimates

Thirteen issues carry an Original estimation. The six closed ones (PKB-27, 28, 29, 30, 36, 37: 11 + 11 + 20 + 24 + 24 + 22) total 112 h, equal to the P02–P06 baseline. The remaining (Open and In Progress) issues total 248 h, while the remaining PA2 baseline is 224 h. The 24 h difference is PKB-32 (benchmark), whose scope overlaps with PKB-42 (P11–P12). The team should close or merge one of them.

## Still missing

No issue has a sprint, and there is no logged work or cost. Sprint velocity, historical burndown by sprint and cost variance therefore stay N/A.

## Points for the team to check

- PKB-29 is Done although its title includes a multilingual candidate. That comparison is still open as PKB-40.
- PKB-37 (P04 pilot evaluation) is assigned to daniar.t3009, while the PA2 plan names Yerkanat as the P04 owner.
- Assignment shows responsibility in the tracker, not authorship of code. See `../contributions.md`.

---

# Earlier snapshot — 23 December 2026 (superseded, kept as history)

Source: five screenshots supplied by the team on 23 December 2026, captured around 20:01 and 20:25 local time. The project overview also shows three team accounts. The overview image is excluded from repository evidence because it displays email addresses. The retained screenshots contain issue assignments and project status, with no need to include the contact details.

| File | Observable evidence |
|---|---|
| youtrack_board_top.png | Board “Разработка проекта PKB”, 30 uncategorized cards, complete Open list, upper In Progress/Done lists, Start sprint button |
| youtrack_board_lower.png | Lower In Progress list and further Done cards, empty To Verify column |
| youtrack_issue_list.png | Explicit issue state and assignee for PKB-19–32 (visible rows), including PKB-27–32 |
| youtrack_assigned_dashboard.png | Marat's five visible unresolved assignments PKB-31/32/26/25/24, historical PKB-15 in starred list |
| youtrack_PKB-14.png | Issue details: Done, assigned to maratyerkanat, due 23 Oct 2026; Open → Done and resolved 21 Oct 2026; comment links PR #1 |

## Board count

| State | Count | Basis |
|---|---:|---|
| Open | 5 | PKB-27, 28, 29, 30, 32 |
| In Progress | 10 | PKB-18–26 and PKB-31 |
| To Verify | 0 | Empty column in supplied board view |
| Done | 15 | Derived as 30 − 5 − 10 − 0; 12 visible board cards plus PKB-14 independently confirmed by its issue details, 2 additional cards outside screenshot |
| Total | 30 | Board's uncategorized row total |

Directly visible Done cards: PKB-1, 2, 5, 6, 7, 8, 9, 11, 12, 13, 15 and 16. The additional issue-detail screenshot establishes PKB-14 as Done and associated with the same board/no-fix-version selection. The derived 15/30 = 50% board completion is a mixed-stage task count, including earlier PA1 work, and should be confirmed against a full board export. Thirteen issue IDs now have direct Done evidence (13/30 = 43.33% lower bound). The board's column header counters display zero for the categorized sprint area; the separate uncategorized row explicitly reports 30 cards. The screenshot shows 'Start sprint' and the no-fix-version selection. Cards show 'Не оценено' (not estimated). A full sprint window, closure history across tasks, time logs, cost rates, actual expenses and approved story points are unavailable.

## Dated completion evidence (PKB-14)

PKB-14, “Comparison of existing systems,” is assigned to maratyerkanat. The issue history explicitly records Open → Done with resolved date **21 October 2026** and due date **23 October 2026**. Using actual resolution date minus due date, its schedule variance is **−2 calendar days** (completed two days early). The comment links PR #1; local Git independently confirms commit `e0f2f8b` and PR #1 merge `ae9c4dc`. No sprint is assigned and both estimation fields are unset. This confirms one dated historical closure and an issue-level deadline result. The sample cannot establish overall sprint velocity, historical burndown, aggregate delivery delay or actual cost variance. PKB-24, the similarly named later issue, remains In Progress in the separate board snapshot.

## Implementation-to-board crosswalk

| Issue | Screenshot assignee | Tracker state | MTR technical evidence / next review |
|---|---|---|---|
| PKB-27 | Daniyal A | Open | P02 PostgreSQL 16/pgvector schema verified on portable runtime; Docker execution still pending |
| PKB-28 | Daniyal A | Open | P02/P05 search and notes API, FTS/cosine/RRF integration verified; issue review pending |
| PKB-29 | daniar.t3009 | Open | P03 local MiniLM validated; P08 multilingual candidate comparison remains |
| PKB-30 | daniar.t3009 | Open | P06 real React views and browser lifecycle passed; issue review pending |
| PKB-31 | maratyerkanat | In Progress | P04 synthetic pilot validation and review forms complete; P07 independent dual annotation still pending |
| PKB-32 | maratyerkanat | Open | Development-only benchmark complete; P09 HNSW, P11 final evaluation and P12 reference workload remain |

Assignment establishes responsibility, and the observed Done status establishes tracker state at capture time. Individual authorship is supported separately by actual Git commits and reviews. Board statuses have not been changed by this documentation update. The screenshot predates the final technical evidence review, so differences should be reconciled by the team before closing issues.
