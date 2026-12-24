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
| Actual sprint velocity | N/A | No sprints defined in YouTrack |
| Actual cost variance | N/A | Need logged hours/cost rates or KZT expenses |
| Actual issue deadline variance | −2 to +56 calendar days | 13 issues due 23 Oct 2026: 11 early, PKB-15 on time, PKB-8 late by 56 days |
| Actual aggregate calendar delay | N/A | Need approved baseline start/date and completed dates across tasks |

Official MTR is course week 5; PA2 schedule is relative to design review. The mapping of these two calendars has not been established. The conditional variance is an illustration of comparison with PA2 week 5, rather than a claim about actual delivery date. Historical actual remaining-effort points are missing. The chart plots the PA2 planned remaining estimate and shows the single verified current snapshot, without inventing a historical completion line. Velocity = accepted task count per sprint (or agreed story points per sprint). Actual cost variance in KZT = earned planned cost − actual expenditure in KZT; if only hours are logged, report baseline earned hours − actual hours separately. No costs or work logs have been supplied.

## Actual tracker snapshot, 24 December 2026

The board holds 41 issues: 6 Open, 2 In Progress, none To Verify and 33 Done (80%). This count mixes PA1, PA2 and MTR issues of different size, so the progress figure remains the estimate-weighted 112/336 = 33.33%. The tracker agrees with it: the closed issues with an estimate (PKB-27, 28, 29, 30, 36, 37) total 112 h.

Closure dates are known for all 33 closed issues: 8 on 21 October, 5 on 22 October, 1 on 23 October, 1 on 18 December and 18 on 23 December. The last group was closed in one day, which reflects updating the board and not the pace of work. Of the 13 closed issues with a due date, 11 were early by 1 or 2 days, PKB-15 was on time and PKB-8 was 56 days late.

No issue belongs to a sprint and no work or cost is logged. Sprint velocity, burndown by sprint and cost variance remain N/A. To calculate them the team needs sprint start and end dates, actual hours per issue and approved costs. See [tracker snapshot](evidence/youtrack_snapshot.md) and [issue-level data](evidence/youtrack_issues.csv).
