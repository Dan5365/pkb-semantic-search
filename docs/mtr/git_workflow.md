# Git publication workflow

## Current repository state (24 December 2026)

- PA2 (`feature/pa2-revised`) was merged into `main` via PR #5 (`bb08873`).
- Initial MTR prototype and report (`feature/mtr-revised`) were merged into `main` via PR #6 (`42f1d51`).
- MTR final review fixes, updated YouTrack evidence, and report updates are on `feature/mtr-final-review` in PR #7 against `main`.

Avoid committing runtime/model caches, generated `.docx` binaries, private notes, or credentials. Review staged paths and author identity before committing so each contributor's commits remain under their actual Git account.

## Merging PR #7 and tagging `mtr`

Merge PR #7 into `main` using a standard **Merge pull request** commit (not *Squash and merge*) so the commit history preserves both contributors (`danial-31` and `Danmur`).

After PR #7 is reviewed, approved, and merged into `main`, fetch `origin/main`, inspect the exact merged commit, and create the `mtr` tag once (never move an existing submitted tag):

```powershell
git fetch origin
git log origin/main -5 --oneline
git tag -l mtr
# Replace MERGED_COMMIT with the inspected, approved MTR merge commit SHA.
git tag -a mtr MERGED_COMMIT -m "MTR approved prototype demonstration"
git push origin refs/tags/mtr
```

Rebuild `reports/MTR_PKB_Semantic_Search.docx` locally with `python reports/build_mtr.py`, verify the exact tagged commit, and upload the Word report and repository link to Moodle only after team approval.
