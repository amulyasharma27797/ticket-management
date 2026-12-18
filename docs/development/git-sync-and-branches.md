# Git sync and branch naming

Human-readable copy of [.cursor/rules/git-sync-with-main.mdc](../../.cursor/rules/git-sync-with-main.mdc) (ticket phases **and** C2 AI phases). Keep both in sync when changing branch rules.

## Sync before start and before push

```bash
git fetch origin
git checkout main
git pull origin main
git checkout -b cursor/phase-N-<summary>     # ticket app phases 0–10
# OR
git checkout -b cursor/aiphase-N-<summary>   # AI phases 0–7
# Existing branch:
git checkout cursor/phase-N-<summary>
# OR
git checkout cursor/aiphase-N-<summary>
git merge origin/main                        # or: git rebase origin/main
```

## When to sync

| Trigger | Action |
|---------|--------|
| Start a new phase or ticket | Pull latest `main`, branch from it |
| Before `git push` | Merge or rebase `origin/main`, resolve conflicts, re-run tests |
| PR merged while you have open work | Update `main`, merge into your feature branch |

## Branch naming

| Track | Pattern | Example |
|-------|---------|---------|
| Ticket app | `cursor/phase-N-<summary>` | `cursor/phase-2-auth` |
| C2 AI assistant | `cursor/aiphase-N-<summary>` | `cursor/aiphase-2-rag` |

## Push checklist

1. `git fetch origin && git merge origin/main` (on feature branch)
2. `./scripts/lint.sh`
3. Backend + frontend tests
4. `git push` only if all checks pass

Never push a branch that is behind `main` without syncing first.