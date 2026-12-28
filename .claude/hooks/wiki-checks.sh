#!/usr/bin/env bash
# Checks the design document (wiki/) before a commit.
#
# Looks at the index only (git diff --cached), never at the working tree, and
# checks three invariants of wiki/CLAUDE.md:
#   1. a {{PLACEHOLDER}} left over from a template  -> blocks the commit
#   2. a new page without an entry in an index      -> warns
#   3. design/ or story/ changed, CHANGELOG not     -> warns
#
# Two modes, the same checks:
#   --json   PreToolUse hook (Bash|PowerShell): reads the hook's JSON on stdin,
#            ignores everything but git commit, answers in JSON, always exits 0.
#   (none)   git hook .git/hooks/pre-commit: text on stderr, exit 1 blocks. The
#            default, so that a call by hand does not print JSON.
#
# Messages are one line each: JSON then needs no escaping of line breaks, which
# is unreliable in Git Bash. The only values put into them are git paths and
# placeholder names made of [A-Za-z0-9_-].
#
# Try it by hand:  bash .claude/hooks/wiki-checks.sh
set -uo pipefail

mode="text"
[ "${1:-}" = "--json" ] && mode="json"

if [ "$mode" = "json" ]; then
  input=$(cat)
  printf '%s' "$input" | grep -qE 'git( -C ("[^"]+"|[^ ]+))? commit' || exit 0
  . "$(dirname "$0")/git-target-dir.sh"
  cd "$git_dir" 2>/dev/null || exit 0
fi

emit_block() { # $1 = reason
  if [ "$mode" = "json" ]; then
    printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}' "$1"
    exit 0
  fi
  printf 'COMMIT STOPPED: %s\n' "$1" >&2
  exit 1
}

emit_warn() { # $1 = warnings
  if [ "$mode" = "json" ]; then
    printf '{"systemMessage":"%s","hookSpecificOutput":{"hookEventName":"PreToolUse","additionalContext":"%s"}}' "$1" "$1"
  else
    printf 'Note: %s\n' "$1" >&2
  fi
  exit 0
}

root=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
cd "$root" || exit 0

staged=$(git -c core.quotePath=false diff --cached --name-only --diff-filter=ACM 2>/dev/null)
[ -z "$staged" ] && exit 0

warnings=""
add_warning() {
  if [ -z "$warnings" ]; then warnings="$1"; else warnings="$warnings  |  $1"; fi
}

# 1. Placeholders of the form {{FIELD}} in added lines. Two exceptions:
#   *_TEMPLATE.md  templates are supposed to contain them
#   `...`          text in backticks talks about a placeholder instead of using it
SCOPE=(-- 'wiki/*.md' ':(exclude)*_TEMPLATE.md')
strip_code() { sed 's/`[^`]*`//g'; }

placeholders=$(git diff --cached -U0 --diff-filter=ACM "${SCOPE[@]}" 2>/dev/null \
  | grep '^+' | strip_code | grep -oE '\{\{[A-Za-z0-9_-]+\}\}' | sort -u | head -6 | tr '\n' ' ')

if [ -n "$placeholders" ]; then
  files=$(git diff --cached --name-only --diff-filter=ACM "${SCOPE[@]}" 2>/dev/null \
    | while read -r f; do
        [ -f "$f" ] && strip_code < "$f" | grep -qE '\{\{[A-Za-z0-9_-]+\}\}' && echo "$f"
      done | head -4 | tr '\n' ' ')
  emit_block "Placeholder in the commit: ${placeholders}in ${files}- a value copied from a template has not been replaced yet. Fill it in or delete the section."
fi

# 2. A new page without an entry in an index. The index is the README.md in its
# own folder or the one above (playable/ -> characters/README.md).
missing=""
while read -r f; do
  [ -z "$f" ] && continue
  case "$f" in
    */README.md|*/_TEMPLATE.md) continue ;;
    wiki/story/characters/*|wiki/story/locations/*|wiki/design/levels/*|wiki/design/mechanics/*|wiki/design/catalog/*) ;;
    *) continue ;;
  esac
  base=$(basename "$f" .md)
  dir=$(dirname "$f")
  found=""
  for readme in "$dir/README.md" "$(dirname "$dir")/README.md"; do
    if [ -f "$readme" ] && grep -qF "$base" "$readme"; then found=1; break; fi
  done
  [ -z "$found" ] && missing="${missing}${f} "
done <<< "$(git diff --cached --name-only --diff-filter=A -- '*.md' 2>/dev/null)"

[ -n "$missing" ] && add_warning "Missing from the index: ${missing}- a new page that no README.md links to does not exist for the next session."

# 3. The changelog.
if echo "$staged" | grep -qE '^wiki/(design|story)/' && ! echo "$staged" | grep -qx 'wiki/CHANGELOG.md'; then
  add_warning "wiki/design/ or wiki/story/ changed, wiki/CHANGELOG.md did not. A decision belongs under [Unreleased]; typos and wording need no entry."
fi

[ -n "$warnings" ] && emit_warn "$warnings"
exit 0
