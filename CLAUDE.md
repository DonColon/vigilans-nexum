# Vigilans Nexum

A tactical RPG in TypeScript on a framework of its own, together with its design document. This file holds the rules every session needs and says where the rest is.

| Folder | Content | Rules |
|---|---|---|
| `src/`, `test/` | the game and its specs | [README.md](README.md): architecture, conventions, content formats |
| `wiki/` | the design document: design, story, numbers | [wiki/CLAUDE.md](wiki/CLAUDE.md) |
| `tools/` | `art-generator` (Python scripts for sprites and tileset), `unit-builder` (`npm run unit-builder`), `sound-generator` (Python scripts for sound effects), `soundboard` and `artboard` (`npm run soundboard`, `npm run artboard`: pages to judge sounds and art and collect feedback), `level-editor` (`npm run level-editor`: page to sketch levels for Claude and change them by hand, writes into `src/assets/data`) | the README in each folder |

## Workflow

- **Never commit or push on `dev` or `main`.** Work happens on `feature/`, `fix/` or `hotfix/` branches from `origin/dev` and reaches `dev` through a pull request. Hooks in `.claude/settings.json` block the rest.
- A merge into `dev` publishes a pre-release and the preview, a merge into `main` the full release and production. Merge only when the user says so.
- GitHub runs under the account **DonColon**; a hook uses it for each push and `gh` command here, without touching the active account. Never run `gh auth switch`.
- **File and folder names are English, always**, and so are code, comments, commits and pull requests. German is for the story's prose, the German half of localised text, and talking with the user.

## Which skill

| Task | Skill |
|---|---|
| Begin work, open the PR into dev, release to production | `release-flow` (`start`, `pr`, `release`) |
| A new mechanic, screen or command in the game | `create-game-feature` |
| Units, items, maps, conversations and other content | `add-content` |
| A `Level sketch:` from the level editor: build the level | `levelcraft` for its page, then `add-content` |
| Feedback from the soundboard: change or add sounds; a `Song sketch:` | `soundboard` |
| Feedback from the artboard: change or add tiles, sprites, sample maps | `artboard` |
| Interface text | `i18n-sync` |
| Specs | `write-feature-spec` |
| See a change running | `verify-in-browser` |
| Design a mechanic, a level, a unit's stats | `mechanicraft`, `levelcraft`, `statcraft` |
| Write a character or a chapter | `charactercraft`, `storycraft` |
| Review the design document | agent Arbiter |

## Design and game

The wiki leads for design, story and numbers; the game implements it.

- **Before design or story work, read [wiki/CLAUDE.md](wiki/CLAUDE.md)**: there the rule is to ask first and write after. It does not apply to code.
- **Before building a mechanic or content, read its page.** The page is missing or silent: that is a gap. Report it, do not invent values.
- Where the two disagree, the game has drifted. Report it, then fix the game, not the page.
- The game references the wiki, never the reverse: `@see wiki/...` on a feature class, a `wiki` field in a JSON document. To find what implements a page, search `src` for its file name.
- A rule and its implementation change in the same pull request.
