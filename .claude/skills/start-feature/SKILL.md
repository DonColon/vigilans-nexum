---
name: start-feature
description: Starts a new feature or fix in Vigilans Nexum - a branch from origin/dev without tracking, and the version in package.json raised exactly once per release. Use when the user begins new work ("ich möchte an X arbeiten", "neues Feature", "Bugfix", "Version 0.x.y") and no fitting feature branch is checked out yet.
argument-hint: "<short-name> [minor|patch]  e.g. unit-sprites minor"
---

# Start a feature or fix

Arguments: `$ARGUMENTS`

## 1. Where things stand

```bash
git status --short
git branch --show-current
git fetch -q origin --prune
```

- Uncommitted changes: do not simply take them along. Ask whether they belong to the new branch or should be stashed.
- A `feature/`, `fix/` or `hotfix/` branch is checked out and the user wants to stay on it: create nothing, go on with step 3.

## 2. Branch

`feature/` for something new, `fix/` for a bug, `hotfix/` for an urgent correction of production. The name is short, English, kebab-case.

```bash
git switch --no-track -c feature/<name> origin/dev
```

Never track `origin/dev`: a plain `git push` would go straight to dev, and the push hook blocks it. The first push is `git push -u origin feature/<name>` (skill `pr-develop`).

## 3. Version: once per release

```bash
git show origin/dev:package.json | grep '"version"'
gh release list --repo DonColon/vigilans-nexum --limit 5
```

CI decides with `.github/scripts/version-rules.js`, so follow the same rule:

- **dev's version has no release yet, or only a pre-release or draft**: the next release is already prepared. Leave the version alone.
- **dev's version is a full release** (type empty or `Latest`): a new version is due, otherwise "Check Version" fails on the pull request.

```bash
npm version minor --no-git-tag-version   # new features
npm version patch --no-git-tag-version   # fixes only
```

Work on `wiki/`, `.claude/`, `README.md` or `CLAUDE.md` alone needs no version: CI neither checks nor releases it.

When the user names a version, use that one. The command changes `package.json` and `package-lock.json`; never create the tag yourself, the release job does.

## 4. Confirm

One line: the branch, and the version (raised or already prepared). Then begin with the work itself, with the skill that fits; the table in `CLAUDE.md` lists them. A mechanic or content that has no page in the wiki yet starts there (`wiki/CLAUDE.md`: ask first, write after), the game follows on the same branch.
