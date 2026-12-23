---
name: rb-finish
description: Final checks and commit conventions for rb-cases. Use before telling the user a change is done, before any commit the user asks for, or when tools/check.sh fails.
---

# Finish a change

1. `tools/check.sh` must end with `check: 0 failure(s)`. Read the WARN lines too: an unreferenced
   file usually means a README link is missing.
2. `git status`: no stray files. Debug wrappers, build logs, `dbg_tb_*` and ZIPs never belong in the
   repo (`__pycache__/` is ignored; logs and scripts are not). Keep them in `~/rb-ws-data/scripts/`.
3. README edits only outside `<!-- BEGIN parts ... END parts -->` and `<!-- BEGIN kicad ... END kicad -->`.
   Every new design must be in the root README designs table and in its product README.
4. If a fact in CLAUDE.md changed (dimensions, a resolved open item such as the RB-06 8" carrier
   pocket, a new generator or folder), update CLAUDE.md in the same change.
5. Report what you looked at (PNG/SVG views, DRC, STEP check) and anything unverified.

## Committing (only when the user asks)

- Work is tracked as GitHub issues in this repo, usually with a title only. Commit message:
  `<issue title> #<n>`, e.g. `Rear mount #4`, then the Co-Authored-By trailer. Ask for the issue
  number if it is not clear. `gh issue list --state all` shows them.
- Commits go straight to `main`. One commit per issue is the norm, containing the generated outputs
  (STL, FCStd, DXF, PNG, KiCad) next to the script change.
