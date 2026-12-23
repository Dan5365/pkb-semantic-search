# Proposed Git publication workflow

The local `feature/mtr` branch is based on PA2 commit `046e775`. Live `origin/main` was `4640bbc` at audit, so PA2 has not been merged into main. Review PA2 integration first or open a stacked MTR PR against `feature/pa2` and retarget after its approval. Avoid accidentally including runtime/model caches, private notes or credentials. The following are proposed commands for the responsible contributors after review. No commits, push, merge, tag or PR were executed for this MTR draft.

```powershell
git status --short
git diff --check
git add .gitignore services/schema.sql services/search.py services/notes.py services/setup.py services/api.py requirements-mtr.txt
git commit -m "MTR: implement transactional note lifecycle and integrated retrieval"
git add frontend/
git commit -m "MTR: implement React search, notes and comparison views"
git add tests/test_mtr.py tests/browser_mtr.py tests/browser_crud_mtr.py
git commit -m "MTR: verify database, model, API and browser scenario"
git add README.md docs/mtr/ reports/build_mtr.py reports/MTR_PKB_Semantic_Search.docx
git commit -m "MTR: record pilot evidence, progress and demonstration report"
```

Review the staged paths and author identity before each commit. If different members make substantive revisions, commit those revisions under their actual accounts and record genuine review activity. The previous contribution table must be updated with those actual records.

After explicit authorization to publish, and once PA2 is merged or the stacked target is agreed:

```powershell
git push -u origin feature/mtr
gh pr create --base main --head feature/mtr --title "MTR: working PKB prototype and pilot evidence" --body "Real PostgreSQL/pgvector retrieval, CRUD, React UI, development-only benchmark, initial tests and MTR progress report."
```

Use `--base feature/pa2` if PA2 remains an open prerequisite. The team reviews and merges the approved PR through the normal workflow. After it is merged and the user expressly approves the tag, fetch and inspect the exact merged version. Never move an existing submitted tag.

```powershell
git fetch origin
git log origin/main -5 --oneline
git tag -l mtr
# Replace MERGED_COMMIT with the inspected, approved MTR commit SHA.
git tag -a mtr MERGED_COMMIT -m "MTR approved prototype demonstration"
git push origin refs/tags/mtr
```

Verify the exact commit and grant instructor access through the team repository. Submit the Word report, repository link and tag in Moodle only after the team approves.
