# Progress against PA2 plan

Baseline: 15 tasks, 336 estimated person-hours over 10 weeks (docs/pa2/project_plan.md). Count a whole task only when the technical deliverable and linked acceptance evidence exist. Estimate-weighted completion uses baseline hours, never actual time spent. Technical completion is separate from team/supervisor sign-off. At MTR, P02 (22), P03 (20), P04 (22), P05 (24), P06 (24) have verified technical outputs, totaling 112 baseline hours. Completion = 112 / 336 × 100 = **33.33%** (5/15 tasks). Acceptance of P01 remains pending, so the completed implementation does not imply all formal dependencies are closed. P03 offline integration uses the cached model with external socket connection blocked; P06 includes live browser primary flows and visible error/empty states, with full usability review still planned. P04 is completion of the pilot/draft annotation workflow, not independent labeling (P07).

| Measure | Value | Interpretation |
|---|---:|---|
| Baseline effort | 336 h | Planned person-hours |
| Verified earned effort (EV proxy) | 112 h | Baseline estimate for completed technical tasks |
| Remaining estimated baseline effort | 224 h | 336 minus 112 |
| Baseline week 5 cumulative planned value (PV) | 186 h | PA2 weeks 1–5, assuming week 5 is the comparable planning checkpoint |
| Conditional schedule variance | −74 h | 112 − 186, estimated-effort units, not elapsed hours |
| Conditional schedule index | 0.602 | EV/PV if aligned to PA2 week 5 |
| Actual sprint velocity | N/A | Need sprint dates and accepted task closures |
| Actual cost variance | N/A | Need logged hours/cost rates or KZT expenses |
| Actual issue deadline variance | −2 calendar days | PKB-14 resolved 21 Oct, due 23 Oct 2026 |
| Actual aggregate calendar delay | N/A | Need approved baseline start/date and completed dates across tasks |

Official MTR is course week 5; PA2 schedule is relative to design review. The mapping of these two calendars has not been established. The conditional variance is an illustration of comparison with PA2 week 5, rather than a claim about actual delivery date. Historical actual remaining-effort points are missing. The chart plots the PA2 planned remaining estimate and shows the single verified current snapshot, without inventing a historical completion line. Velocity = accepted task count per sprint (or agreed story points per sprint). Actual cost variance in KZT = earned planned cost − actual expenditure in KZT; if only hours are logged, report baseline earned hours − actual hours separately. No costs or work logs have been supplied.

## Actual tracker snapshot

The team supplied YouTrack screenshots dated 23 December 2026. The uncategorized board shows 30 cards, 5 Open, 10 In Progress and an empty To Verify column. The remaining 15 Done cards (50% of the board) are calculated by subtraction. Twelve Done cards are directly visible on the board and PKB-14 is independently confirmed Done in its issue detail (13/30 = 43.33% confirmed lower bound). Two additional Done cards are outside the screenshots. This count mixes PA1 and implementation tasks. The technical PA2 completion estimate remains 112/336 = 33.33%.

PKB-27/28 are assigned to Daniyal Adilbekuly, PKB-29/30 to Daniyal Tapishev, and PKB-31/32 to Marat Yerkanat. The five Open implementation issues and PKB-31 In Progress require reconciliation against the new MTR technical results and their broader acceptance criteria. See [tracker snapshot](evidence/youtrack_snapshot.md) and [issue-level data](evidence/youtrack_issues.csv).

The additional PKB-14 history gives the first verified dated completion: resolved 21 October 2026 against due date 23 October 2026. Actual minus due equals −2 calendar days (early completion). The issue links PR #1 and local Git confirms `e0f2f8b` and merge `ae9c4dc`. See [issue history](evidence/youtrack_issue_history.csv). One historical closure does not establish the aggregate project schedule variance.

The board is uncategorized, the Start sprint button is visible and displayed estimates are unset. Actual velocity, historical actual burndown, aggregate calendar delay and cost variance therefore remain N/A. Required fields: sprint start/end, issue key, baseline estimate, actual hours, accepted date, reviewer, actual expenses and approved budget. See progress_data.csv and charts/burndown.png.
