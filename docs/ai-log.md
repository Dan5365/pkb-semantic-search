# AI Use Statement & Log (`docs/ai-log.md`)

**Project:** PKB Semantic Search (`Dan5365/pkb-semantic-search`)  
**Policy Compliance:** Mandatory disclosure of generative AI assistance for Capstone Project (PA1, PA2, MTR, Final Defense — Astana IT University, School of Software Engineering).

---

## 1. AI Use Statement

Generative AI tools were used strictly as **assistive instruments** for rubric completeness checks, Markdown/IEEE formatting, English prose proofreading, and targeted debugging/test scaffolding.

On 24 December 2026, Tapishev Daniyal led the MTR final review: he reviewed the report and checklist, refreshed the YouTrack data, prepared the demo and contribution updates, and applied two small fixes (`frontend/src/style.css` layout and `services/search.py` token-offset excerpt slicing). An AI coding assistant was used only as a light helper for debugging and test scaffolding on those fixes. Daniyal verified the changes, and the team reviewed them in PR #7.

The team authored and remains fully responsible for:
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
| 2026-12-24 | Tapishev Daniyal | AI coding assistant | MTR final review: light debugging and test scaffolding assistance for two small fixes (`frontend/src/style.css` layout and `services/search.py` offset-based excerpts) | Daniyal led the report/checklist review, YouTrack refresh, demo script, and contribution updates, and verified the two small code fixes and new tests. Pilot metrics of 23 December were not changed | Verified 16 `pytest` tests and two browser scenarios ([record](mtr/evidence/final_review_2026-12-24.md)); reviewed in PR #7 by Daniyal Adilbekuly (`Danmur`) |

---

## 3. Ongoing Logging Rule

For the remaining milestones through **Final Defense**, append a row to Section 2 whenever an AI tool assists with:
- Proofreading or formatting technical documentation and bibliography entries
- Checking report structure against course rubrics
- Debugging assistance, code changes or test scaffolding

> **Reminder for defense:** Each team member must be able to explain every file, formula, metric, and design trade-off in their assigned area without reading notes.
