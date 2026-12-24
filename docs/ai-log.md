# AI Use Statement & Log (`docs/ai-log.md`)

**Project:** PKB Semantic Search (`Dan5365/pkb-semantic-search`)  
**Policy Compliance:** Mandatory disclosure of generative AI assistance for Capstone Project (PA1, PA2, MTR, Final Defense — Astana IT University, School of Software Engineering).

---

## 1. AI Use Statement

Up to 23 December 2026, generative AI tools were used as **assistive instruments** for rubric completeness checks, Markdown/IEEE formatting, and English prose proofreading.

On 24 December 2026, Claude (Anthropic) was used more widely for the MTR final review. It wrote the code, tests and documentation changes of the branch `feature/mtr-final-review` at the request of Tapishev Daniyal, and ran the checks. The exact scope is in the last row of Section 2. These changes must be reviewed by the team before merge.

The team remains fully responsible for:
- All problem framing, survey collection, requirements, architectural decisions, and project planning.
- Verifying every bibliographic reference, DOI, arXiv ID, page range, and technical claim against primary sources (ACL Anthology, ACM DL, IEEE Xplore, NeurIPS Proceedings, arXiv, official documentation).
- Writing, reviewing, running, testing, and defending all code, database schemas, UI screens, and experimental results during oral defense.

No raw AI output is submitted blindly, and no survey responses, interviews, Git contributions, or experimental metrics were fabricated with AI.

---

## 2. Usage Log

| Date | Team Member | Tool / Model | Task / Prompt Purpose | What Was Accepted / Modified / Rejected | Verification Performed |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-10-22 | Team (Adilbekuly Daniyal, Marat Yerkanat, Tapishev Daniyal) | Gemini | Structuring README and initial Markdown templates (PA1) | Accepted section layout headings; replaced all generic text with team-specific PKB scope and YouTrack links; rejected boilerplate descriptions | Reviewed by team in PR |
| 2026-12-18 | Adilbekuly Daniyal | Gemini | Auditing public GitHub repo against PA1 rubric (file checklist, literature count, survey consistency) | Accepted checklist of missing PA1 artifacts (`charter.md`, `scope.md`, `ai-log.md`, `pa1` tag) and caught survey 75% vs. "half" wording error; manually edited all repository files | Cross-checked directly against files in `main` branch |
| 2026-12-18 | Adilbekuly Daniyal | Gemini | Formatting existing literature list into IEEE style and structuring comparison tables for additional technical alternatives (PA1) | Accepted IEEE citation formatting and table layout; manually rewrote technical trade-offs to match our local PostgreSQL/`pgvector` and Docker Compose constraints; rejected generic boilerplate descriptions and unverified claims | Verified all 15 DOIs, arXiv IDs, and page ranges against ACL Anthology, ACM DL, IEEE Xplore, NeurIPS Proceedings, and arXiv; reviewed final tables in PR |
| 2026-12-23 | Adilbekuly Daniyal, Marat Yerkanat | Gemini | Checking PA2 report structure against official rubric (SRS, standards, diagrams, 10-page limit) and proofreading English prose | Accepted rubric checklist notes (clipped diagram labels, missing AI Use Statement, draft branch wording) and light wording edits; rejected unrequested structural changes; all SRS items, ADRs, PlantUML views, and 10-week estimates remained team-authored | Cross-checked against PA2 rubric and repository artifacts (`docs/pa2/`, `docs/adr/`, `docs/diagrams/`) |
| 2026-12-23 | Team (Adilbekuly Daniyal, Marat Yerkanat, Tapishev Daniyal) | Gemini | Checking MTR progress report against official rubric, YouTrack board consistency, and proofreading English prose | Accepted feedback on updating YouTrack statuses/screenshots, adding AI Use Statement, and removing draft wording; rejected speculative progress claims; all backend/frontend code, 15 `pytest` tests, live demos, and pilot dev metrics were authored and executed by the team | Verified against local PostgreSQL 16/`pgvector 0.8.2` prototype, `pytest` output, live browser checks, and updated YouTrack board |
| 2026-12-24 | Tapishev Daniyal | Claude (Anthropic) | MTR final review: proofread the Word report and checklist, refresh YouTrack data, run the live demo, make small fixes in the frontend and embedding module | Written by Claude: layout fix in `frontend/src/style.css`, chunk text fix in `services/search.py`, `.gitattributes`, new test checks, updates of `docs/mtr/`, this log and `reports/build_mtr.py`, new screenshots. Pilot metrics of 23 December were not changed | Run by Claude: 16 `pytest` tests, two browser scenarios, comparison of embeddings before and after ([record](mtr/evidence/final_review_2026-12-24.md)). Review by Tapishev Daniyal and a second team member: pending |

---

## 3. Ongoing Logging Rule

For the remaining milestones through **Final Defense**, append a row to Section 2 whenever an AI tool assists with:
- Proofreading or formatting technical documentation and bibliography entries
- Checking report structure against course rubrics
- Debugging assistance, code changes or test scaffolding

> **Reminder for defense:** Each team member must be able to explain every file, formula, metric, and design trade-off in their assigned area without reading notes.
