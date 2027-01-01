#!/usr/bin/env sh
# Shared by check-commit-branch.sh and check-push-target.sh: finds the directory a
# git commit / git push really runs in. The hook itself always runs in the main
# checkout, while an agent in a worktree commits there, by "cd <worktree> && git
# commit" or "git -C <worktree> commit".
#
# Expects the hook's JSON in $input and sets $git_dir. Falls back to "." - the main
# checkout - when no directory is named or the named one does not exist.

# Undo the JSON escapes: \\ -> / (Windows paths), \" -> "
git_norm=$(printf '%s' "$input" | sed -e 's/\\\\/\//g' -e 's/\\"/"/g')

# Only what stands before the git commit / push counts for cd.
git_before=$(printf '%s' "$git_norm" | sed -E 's/git( -C ("[^"]+"|[^ "]+))? (commit|push).*//')

git_cd=$(printf '%s' "$git_before" \
	| grep -oE '(^|[^A-Za-z-])(cd|Set-Location|pushd) +("[^"]+"|'"'"'[^'"'"']+'"'"'|[^ "&;|]+)' \
	| tail -n 1 \
	| sed -E 's/^.*(cd|Set-Location|pushd) +//; s/^["'"'"']//; s/["'"'"']$//')

git_c=$(printf '%s' "$git_norm" \
	| grep -oE 'git -C ("[^"]+"|'"'"'[^'"'"']+'"'"'|[^ "]+) +(commit|push)' \
	| head -n 1 \
	| sed -E 's/^git -C //; s/ +(commit|push)$//; s/^["'"'"']//; s/["'"'"']$//')

is_absolute() {
	case "$1" in /*|[A-Za-z]:/*|[A-Za-z]:) return 0 ;; esac
	return 1
}

git_dir="."
[ -n "$git_cd" ] && git_dir="$git_cd"
if [ -n "$git_c" ]; then
	if is_absolute "$git_c" || [ "$git_dir" = "." ]; then
		git_dir="$git_c"
	else
		git_dir="$git_dir/$git_c"
	fi
fi
[ -d "$git_dir" ] || git_dir="."
