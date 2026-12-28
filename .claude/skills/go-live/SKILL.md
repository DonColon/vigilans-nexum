---
name: go-live
description: Releases Vigilans Nexum from dev to main and production - scope and version check, a look at the preview, PR dev to main, watching release and deploy, smoke test of the live game, branch cleanup. Use for "PR nach main", "setz es produktiv", "go live", "Release", "ist gemerged, jetzt main".
argument-hint: "[optional: version]"
---

# Release: dev → main → production

A merge into `main` publishes the full release and deploys to Netlify production. A fully released version can not be overwritten, only followed by a higher one.

## 1. Scope

```bash
git fetch -q origin --prune
gh pr list --base dev --state open              # does one of these belong in the release? Ask
git log --oneline --no-merges origin/main..origin/dev
git show origin/dev:package.json | grep '"version"'
gh release list --repo DonColon/vigilans-nexum --limit 5
```

- Nothing between main and dev: there is nothing to release, say so.
- The version must be higher than the latest full release; a pre-release of the same version is expected. Otherwise raise it on a `fix/` branch through `pr-develop`, never directly on dev.

## 2. Is dev healthy?

- The last CI run on dev is green, release and deploy included: `gh run list --branch dev --limit 3`.
- Open the preview this run deployed (URL in the "Deploy Application" job) and reach the title screen and the first map without a console error. A 200 from `curl` proves nothing.
- **Saves:** did the shape of the saved run, a store in `src/game.config.ts` or an id in `campaign.json` change since main? Then a player's existing save is at risk. Say so before the release and check that an old save still loads.

## 3. PR dev → main

```bash
gh pr create --base main --head dev --title "Release <version>" --body-file <scratchpad>/release.md
```

The body lists what players notice, the pull requests it contains and the findings on saves, then the attribution line. Wait for the required checks.

## 4. Merge

Only when the user says so: `gh pr merge <nr> --merge`. **Never with `--delete-branch`**, that would delete `dev`. Otherwise wait for "ist gemerged".

## 5. After the merge

- Watch the run on main until release and deploy are through: `gh run watch <id>`, in the background.
- `gh release view v<version>`: not a pre-release, its tag on the merge commit.
- Open the production game (URL in the README's badge or the deploy job) and check it as in step 2. The service worker may still serve the old build on the first visit, so reload once and compare the version or a new feature.
- Something is broken: tell the user at once and propose either a `hotfix/` or going back to the previous Netlify deploy. Do neither unasked.

## 6. Clean up

```bash
git switch dev && git pull --ff-only
git branch --merged origin/main | grep -E '^\s+(feature|fix|hotfix)/' | xargs -r git branch -d
```

List the remote branches that are fully merged and ask before deleting them: `git branch -r --merged origin/main | grep -E 'origin/(feature|fix|hotfix)/'`. From `dev` the push hook blocks `git push --delete`, so use `gh api -X DELETE repos/DonColon/vigilans-nexum/git/refs/heads/<branch>`. A branch that is not fully merged stays; name it, never force with `-D`.

## 7. Report

Version, release link, result of the smoke test in production, branches deleted and left over.
