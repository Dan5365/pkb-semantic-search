# MTR rubric evidence (40 points)

| Criterion | Points | Requirement | Status | Evidence | Limitations |
|---|---:|---|---|---|---|
| Core functionality | 15 | Real core scenario, at least 25% | Done | database.txt, pytest.txt, browser.txt, screenshots, progress.md | Prototype; final workload and usability review pending |
| Technical reasoning | 10 | Explain design, validation, method and tests | Done | PA2 ADRs, source, evaluation_protocol.md, pilot_dev.json, risk register | Final multilingual and HNSW experiments remain |
| Individual understanding | 10 | Each student explains own work and decisions | Partial | contributions.md, YouTrack assignments of 24 December in evidence/youtrack_snapshot.md, individual_speeches.md, defense_questions.md | Each member still has to confirm which code they wrote |
| Progress against plan | 5 | Actual sprint velocity, burndown, schedule/cost variance, revised plan | Partial | progress.md, sprint_plan.md, progress_data.csv, charts/burndown.png, YouTrack snapshot of 24 December, closure dates of 33 issues, deadline variance of 13 issues | No sprints, logged hours or costs in the tracker, so velocity and cost variance stay N/A |

## Final review, 24 December 2026

- [x] Word report proofread and rebuilt from `reports/build_mtr.py`
- [x] AI Use Statement added to the Word report (section 14); `docs/ai-log.md` updated
- [x] Application and YouTrack screenshots recaptured
- [x] Tests and both browser scenarios repeated: [final review run](evidence/final_review_2026-12-24.md)
- [ ] Each member confirms their part in `contributions.md`
- [ ] Database locale of the recorded pilot confirmed (`SHOW lc_ctype;`)
- [ ] PKB-32 and PKB-42 overlap resolved in YouTrack
- [ ] PR approved and merged by another team member
- [ ] Tag `mtr` set on the merged commit, only after the merge
- [ ] Repository link and Word report uploaded to Moodle

The Word file is not stored in the repository. Build it with `python reports/build_mtr.py` (needs `python-docx` and `matplotlib`).
