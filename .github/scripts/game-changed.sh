#!/usr/bin/env sh
# Prints "true" when the game itself differs between a base commit and HEAD, and
# "false" when only the design document, the generators and pages under tools/,
# the Claude Code setup or the two root documents do. Such a change needs no new version, build, release or deployment.
#
# Without a usable base it prints "true": rather build once too often.
#
# Usage: game-changed.sh <base>

if ! git rev-parse -q --verify "${1:-none}^{commit}" >/dev/null; then
	echo true
	exit 0
fi

files=$(git -c core.quotePath=false diff --name-only --no-renames "$1" HEAD) || { echo true; exit 0; }

if printf '%s\n' "$files" | grep -v '^$' | grep -qvE '^(wiki/|\.claude/|tools/(art-generator|unit-builder|sound-generator|soundboard|artboard|level-editor)/|CLAUDE\.md$|README\.md$)'; then
	echo true
else
	echo false
fi
