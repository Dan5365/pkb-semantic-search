# YouTrack board snapshot — 23 December 2026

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
