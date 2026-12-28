#!/usr/bin/env sh
# PreToolUse hook (Bash|PowerShell): blocks git commit on dev and main, which only
# change through a pull request. Reads the hook's JSON on stdin; exit 2 blocks the
# command and hands the message to Claude.

input=$(cat)

printf '%s' "$input" | grep -qE 'git( -C ("[^"]+"|[^ ]+))? commit' || exit 0

. "$(dirname "$0")/git-target-dir.sh"

branch=$(git -C "$git_dir" branch --show-current 2>/dev/null)
case "$branch" in
	dev|main)
		echo "Committing on $branch is not allowed. Create a branch first: git switch --no-track -c feature/<name> origin/dev" >&2
		exit 2
		;;
esac

exit 0
