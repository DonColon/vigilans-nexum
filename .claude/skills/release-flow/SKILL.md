---
name: release-flow
description: Branch, version, pull request and release of Vigilans Nexum. Use to begin new work ("ich möchte an X arbeiten", "neues Feature", "Bugfix"), to finish it ("committe und mach einen PR", "PR zu dev"), and to release dev to main and production ("PR nach main", "setz es produktiv", "go live", "ist gemerged, jetzt main").
argument-hint: "start <name> | pr | release"
---

# From branch to production

Arguments: `$ARGUMENTS`. Pick the one part that fits the argument or the request, and do only that part:

| Part | When | Where |
|---|---|---|
| **start** | new work, and no fitting branch is checked out | *Start* below |
| **pr** | the work is done and goes into `dev` | *Pull request into dev* below |
| **release** | `dev` goes to `main` and production | read [release.md](release.md) |

## Rules for all three

- Never commit or push on `dev` or `main`. **Merge only when the user says so**, with `gh pr merge <nr> --merge` (merge commits, as in the history).
- The hook `use-github-account.mjs` runs every push and `gh` command here as **DonColon**, for that command only. Never use `gh auth switch`: it would change the account for other projects too.
- **Documentation only** means that nothing but `wiki/`, `.claude/`, `README.md` or `CLAUDE.md` changed. It needs no new version, and CI neither builds nor releases it.

### Version: raised once per release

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

When the user names a version, use that one. The command changes `package.json` and `package-lock.json`; never create the tag yourself, the release job does.

## Start

### 1. Where things stand

```bash
git status --short
git branch --show-current
git fetch -q origin --prune
```

- Uncommitted changes: do not simply take them along. Ask whether they belong to the new branch or should be stashed.
- A `feature/`, `fix/` or `hotfix/` branch is checked out and the user wants to stay on it: create nothing, only check the version.

### 2. Branch and version

`feature/` for something new, `fix/` for a bug, `hotfix/` for an urgent correction of production. The name is short, English, kebab-case.

```bash
git switch --no-track -c feature/<name> origin/dev
```

Never track `origin/dev`: a plain `git push` would go straight to dev, and the push hook blocks it. Then apply the version rule above.

### 3. Confirm

One line: the branch, and the version (raised or already prepared). Then begin with the work itself, with the skill that fits; the table in `CLAUDE.md` lists them. A mechanic or content that has no page in the wiki yet starts there (`wiki/CLAUDE.md`: ask first, write after), the game follows on the same branch.

## Pull request into dev

A merge into `dev` publishes a **pre-release** and deploys the Netlify **preview**, always at https://dev--vigilans-nexum.netlify.app.

### 1. Branch

```bash
git branch --show-current
git rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>/dev/null
```

- On `dev` or `main`: stop. Create a branch first (*Start*); `git switch --no-track -c` takes the working tree along.
- The upstream must never be `origin/dev` (then `git branch --unset-upstream`).

### 2. Checks

**Documentation only**: `npx vitest run test/tools/WikiReferences.spec.ts` is enough, and all CI runs for it; say that the rest was skipped. A changed hook is tested with sample input as well.

Everything else: all must pass; report failures with their output. The first four are independent of each other, so run them at the same time:

```bash
npx tsc --noEmit
npm run lint
npm run format:check
npm run test:coverage
```

Then the production build in a real browser, in this order: `npm run build`, `npm run test:smoke`.

- SonarCloud wants at least **80 % coverage on new code**. Missing specs: skill `write-feature-spec`.
- Interface strings touched: skill `i18n-sync`.
- A generator under `tools/` touched: run it and commit its output with it. `test/tools/GeneratedAssets.spec.ts` compares the lists with the files.
- A visible change that nobody has looked at yet: skill `verify-in-browser` first. Do not call something done that was never seen running.
- `package.json` holds a version that is not fully released yet (the version rule above).

### 3. Keep the documentation true

- A new feature, command, document shape or convention: update `README.md` and the project skill that describes it (`create-game-feature`, `add-content`, ...).
- A **design decision or number** belongs in the wiki, which leads over the game. Change `wiki/` in the same pull request, by the rules of `wiki/CLAUDE.md`, its changelog included.
- **A changed wiki page**: search `src` for its file name. Whatever implements it follows in the same pull request, or the PR body names it as open.

### 4. Commit

- `git add` with concrete paths only. New files and folders have English names. No `.env*`, `test-results/`, `playwright-report/`, screenshots.
- Conventional Commits in English as in the history (`feat: ...`, `fix: ...`, `test: ...`, `ci: ...`, `docs: ...`), ending with the Co-Authored-By line from the system reminder.
- Several logical parts are several commits.

### 5. Push and open the PR

```bash
git push -u origin <branch>
gh pr create --base dev --head <branch> --title "<title>" --body-file <scratchpad>/pr.md
```

**The title becomes a line in the release notes**, which GitHub generates from the merged pull requests. Write it for a reader of the release ("Units walk with animated sprites"), not `Feature doncolon`.

Body:

```
## What
- ...
## Why
...
## Tested
- Browser: <what was seen running> | not applicable
- tsc / lint / format / specs / smoke: <result>
## Wiki
<pages changed, gaps found> | nothing
```

Then the attribution line from the system reminder.

### 6. CI and report

`gh pr checks <nr> --watch` in the background. Required are Check Version, Check Code Quality, Build Application and Smoke Test Application. Fix what fails on the same branch.

Report the PR link, one sentence on the content and the state of the checks. The merge waits for the user.
