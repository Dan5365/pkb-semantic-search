# AI Use Statement & Log (`docs/ai-log.md`)

**Project:** PKB Semantic Search (`Dan5365/pkb-semantic-search`)  
**Policy Compliance:** Mandatory disclosure of generative AI assistance for PA1 (Astana IT University).

---

## 1. AI Use Statement

Generative AI tools were used strictly as **assistive instruments** during planning, documentation auditing, bibliography formatting, and structuring templates. The team remains fully responsible for:
- All problem framing, survey collection, and architectural decisions.
- Verifying every bibliographic reference, DOI, page number, and technical claim against primary sources (ACL Anthology, ACM DL, IEEE Xplore, NeurIPS Proceedings, official documentation).
- Writing, reviewing, running, and defending all code and experimental results during oral defense.

No raw AI output is submitted blindly, and no experimental metrics, survey responses, or interviews were fabricated with AI.

---

## 2. Usage Log

| Date | Team Member | Tool / Model | Task / Prompt Purpose | What Was Accepted / Modified / Rejected | Verification Performed |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-10-22 | Team | AI assistant | Structuring README and initial markdown templates | Accepted layout headings; replaced all generic text with team-specific PKB facts and YouTrack links | Reviewed by team in PR |
| 2026-12-18 | Adilbekuly Daniyal | Gemini | Auditing public GitHub repo against PA1 rubric (file checklist, literature count, IEEE formatting, tech alternatives, survey consistency) | Identified missing `charter.md`, `scope.md`, `ai-log.md`, `pa1` tag; spotted `docs/interviews.md` broken link and 75% vs "half" discrepancy in `survey.md` | Cross-checked directly against files in `main` branch |
| 2026-12-18 | Adilbekuly Daniyal | Gemini | Formatting existing literature list into IEEE style and searching 3 additional peer-reviewed IR papers (Reimers & Gurevych 2020, Khattab & Zaharia 2020, Lewis et al. 2020) | Generated draft IEEE bibliography and expanded `docs/comparison_technologies.md` alternatives | **Pending team sign-off:** confirm each DOI/page range directly on ACL Anthology / IEEE / ACM before final PA1 PDF submission |

---

## 3. Ongoing Logging Rule

For every future milestone (Pre-defense 1, Pre-defense 2, Final Defense), append a row to Section 2 whenever an AI tool helps with:
- Drafting or refactoring code / SQL / Dockerfiles
- Debugging or writing unit tests
- Literature discovery or summarization
- Generating synthetic fixture data or editing report prose

> **Reminder for defense:** Each team member must be able to explain every file, formula, metric, and design trade-off in their assigned area without reading notes.
