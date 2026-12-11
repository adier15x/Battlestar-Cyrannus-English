# Synchronizing the Spanish edition

| English revision | Spanish source | Included |
| --- | --- | --- |
| en.1 | `a8e6fcde2c4ec2c169f17d3503897162fc813437` | Spanish `main` through The Dark Forest: Beyond Reality |

The English repository's initial `main` points at the exact Spanish source commit. This preserved the complete Git history and all 1,512 tracked files. The localization branch applies the English data, index, and documentation on top.

To synchronize again:

1. Fetch Spanish `main` read-only into a separate remote and pin the exact commit. Create a clean detached worktree for that snapshot. Compare file and license changes before copying them.
2. Open an English branch from the current English `main`. Incorporate upstream source changes with Git and resolve overlaps with the English text using the pinned source and the translation memory. Preserve upstream assets and historical records.
3. Run `localize.py inventory --source /path/to/spanish-snapshot --repo .`. Unchanged strings reuse the memory. Add reviewed entries for `pending` strings and check manifest changes. Remove obsolete aliases where upstream has added a display name.
4. Run `localize.py apply --source /path/to/spanish-snapshot --repo .` then `localize.py verify --source /path/to/spanish-snapshot --repo . --base <Spanish-SHA>`. The renderer starts from the pinned source and applies only registered prose and native display aliases. The verifier rejects any other byte change in the playable data and any unrelated tracked file change.
5. Run the native and static regressions described in the validation report. Record the new SHA, coverage, and remaining review findings, then submit the English branch for review.

Run the scripts from the repository root as `python docs/localization/localize.py …`. The Spanish historical ZIPs remain archival. The current English tree replaces translated text through the repository, including when synced source patches introduce updates.
