#!/usr/bin/env sh
# PreToolUse hook (Bash|PowerShell): blocks every git push to dev or main, which only
# change through a pull request - a push there also releases and deploys. Checked are
# - a target named in the command (git push origin dev, HEAD:main, refs/heads/dev),
# - the current branch in the directory the push runs in (see git-target-dir.sh),
# - the current branch's upstream, e.g. a feature branch tracking origin/dev.
# Reads the hook's JSON on stdin; exit 2 blocks the command, the message goes to Claude.

input=$(cat)

printf '%s' "$input" | grep -qE 'git( -C ("[^"]+"|[^ ]+))? push' || exit 0

block() {
	echo "Pushing to $1 is not allowed - dev and main change only through a pull request. Push the branch to its own remote branch: git push -u origin <branch>" >&2
	exit 2
}

target=$(printf '%s' "$input" \
	| grep -oE 'git( -C [^ ]+)? push[^"&|;]*[ :+](refs/heads/)?(dev|main)([ "&|;\\]|$)' \
	| grep -oE '(dev|main)([ "&|;\\]|$)' | head -n 1 | grep -oE 'dev|main')
[ -n "$target" ] && block "$target"

. "$(dirname "$0")/git-target-dir.sh"

branch=$(git -C "$git_dir" branch --show-current 2>/dev/null)
case "$branch" in dev|main) block "$branch" ;; esac

upstream=$(git -C "$git_dir" rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>/dev/null)
case "$upstream" in origin/dev|origin/main) block "$upstream (upstream of $branch)" ;; esac

exit 0
