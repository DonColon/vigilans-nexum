---
name: pr-develop
description: Finishes a feature or fix in Vigilans Nexum and opens the pull request into dev - checks, live verification, commit, push, PR. Use for "committe und mach einen PR", "PR zu dev/develop", "mach den PR".
argument-hint: "[optional: short description]"
---

# Pull request into dev

A merge into `dev` publishes a **pre-release** and deploys the Netlify **preview**.

## 1. Branch

```bash
git branch --show-current
git rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>/dev/null
```

- On `dev` or `main`: stop. Create a branch first (skill `start-feature`); `git switch --no-track -c feature/<name> origin/dev` takes the working tree along.
- The upstream must never be `origin/dev` (then `git branch --unset-upstream`).

## 2. Checks

All must pass; report failures with their output. The first four are independent of each other, so run them at the same time:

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
- Version: `package.json` must hold a version that is not fully released yet (skill `start-feature`, step 3).

Changes to `wiki/`, `.claude/`, `README.md` or `CLAUDE.md` alone need only `npx vitest run test/tools/WikiReferences.spec.ts`, which is also all CI runs for them; say that the rest was skipped. They need no new version. A changed hook is tested with sample input as well.

## 3. Keep the documentation true

- A new feature, command, document shape or convention: update `README.md` and the project skill that describes it (`create-game-feature`, `add-content`, ...).
- A **design decision or number** belongs in the wiki, which leads over the game. Change `wiki/` in the same pull request, by the rules of `wiki/CLAUDE.md`, its changelog included.
- **A changed wiki page**: search `src` for its file name. Whatever implements it follows in the same pull request, or the PR body names it as open.

## 4. Commit

- `git add` with concrete paths only. New files and folders have English names. No `.env*`, `test-results/`, `playwright-report/`, screenshots.
- Conventional Commits in English as in the history (`feat: ...`, `fix: ...`, `test: ...`, `ci: ...`, `docs: ...`), ending with the Co-Authored-By line from the system reminder.
- Several logical parts are several commits.

## 5. Push and open the PR

The hook `use-github-account.mjs` runs every push and `gh` command here as **DonColon**, for that command only. Never use `gh auth switch`: it would change the account for other projects too.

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

## 6. CI

`gh pr checks <nr> --watch` in the background. Required are Check Version, Check Code Quality, Build Application and Smoke Test Application. Fix what fails on the same branch.

## 7. Report

The PR link, one sentence on the content, the state of the checks. **Do not merge** unless the user says so; then `gh pr merge <nr> --merge` (merge commits, as in the history).
