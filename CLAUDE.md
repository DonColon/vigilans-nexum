# Vigilans Nexum

A tactical RPG in TypeScript on a framework of its own. Architecture, conventions and content formats are in [README.md](README.md); this file holds only the rules every session needs.

## Workflow

- **Never commit or push on `dev` or `main`.** Work happens on `feature/`, `fix/` or `hotfix/` branches from `origin/dev` and reaches `dev` through a pull request. Hooks in `.claude/settings.json` block the rest.
- A merge into `dev` publishes a pre-release and the preview, a merge into `main` the full release and production. Merge only when the user says so.
- GitHub runs under the account **DonColon**; a hook uses it for each push and `gh` command here, without touching the active account. Never run `gh auth switch`.

| Step | Skill |
|---|---|
| Begin a feature or fix: branch, version | `start-feature` |
| Finish it: checks, commit, PR into dev | `pr-develop` |
| Release dev to main and production | `go-live` |

## Design

The design document is in `wiki/` and leads for design, story and numbers. Where the game disagrees, the game has drifted: report it, do not invent values.

- **Before design or story work, read [wiki/CLAUDE.md](wiki/CLAUDE.md)**: there the rule is to ask first and write after. It does not apply to code.
- The agents Lorekeeper (story), Rulewright (design) and Arbiter (review) work in `wiki/`.
- The game references the wiki, never the reverse: `@see wiki/...` on a feature class, a `wiki` field in a JSON document. To find what implements a page, search `src` for its file name.
- A rule and its implementation change in the same pull request.
