/**
 * PreToolUse hook (Bash|PowerShell): runs git push and gh as DonColon, for that
 * one command only. It puts the account's token in front of the command as
 * GH_TOKEN, which gh reads before its active account - and git push with it,
 * since gh is git's credential helper for github.com. `gh auth switch` would
 * change the account for every project and session on the machine.
 *
 * Only the lookup is written into the command, never the token itself. A command
 * aimed at a repository that is not DonColon's is left alone. No permission
 * decision is returned, so the usual prompts still apply.
 */
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";

const ACCOUNT = "DonColon";
const PATH = `("[^"]+"|'[^']+'|[^\\s"'&;|]+)`;
const NEEDS_ACCOUNT = new RegExp(`(^|[^\\w./-])(git(\\s+-C\\s+${PATH})?\\s+push|gh\\s+(pr|api|release|run|repo|workflow|issue|secret|variable|cache))(?![\\w-])`);

const { tool_name: tool, tool_input: input, cwd = process.cwd() } = JSON.parse(readFileSync(0, "utf8"));
const command = input?.command ?? "";
const match = NEEDS_ACCOUNT.exec(command);

if (match && !/GH_TOKEN["']?\s*=/.test(command) && originOf(targetDirectory(match))) {
	const lookup = `gh auth token --hostname github.com --user ${ACCOUNT}`;
	const prefix =
		tool === "PowerShell"
			? `$env:GH_TOKEN = (${lookup}); if (-not $env:GH_TOKEN) { exit 1 }; try {\n${command}\n} finally { Remove-Item Env:GH_TOKEN }`
			: `GH_TOKEN="$(${lookup})" && export GH_TOKEN || exit 1\n${command}`;

	console.log(JSON.stringify({ hookSpecificOutput: { hookEventName: "PreToolUse", updatedInput: { ...input, command: prefix } } }));
}

/** Where the command runs: the last cd before it, then its own -C, else the session's directory. */
function targetDirectory(found) {
	const before = command.slice(0, found.index);
	const cd = [...before.matchAll(new RegExp(`(?:^|[^\\w-])(?:cd|pushd|Set-Location)\\s+${PATH}`, "g"))].at(-1)?.[1];
	const own = found[0].match(new RegExp(`-C\\s+${PATH}`))?.[1];

	return [cd, own].filter(Boolean).reduce((directory, path) => resolve(directory, windowsPath(path.replace(/^["']|["']$/g, ""))), cwd);
}

/** Git Bash writes C:\ as /c/, which Node does not understand. */
function windowsPath(path) {
	return process.platform === "win32" ? path.replace(/^\/([a-zA-Z])(?=\/|$)/, "$1:/") : path;
}

function originOf(directory) {
	try {
		const url = execFileSync("git", ["-C", existsSync(directory) ? directory : cwd, "remote", "get-url", "origin"], { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] });
		return new RegExp(`github\\.com[:/]${ACCOUNT}/`, "i").test(url);
	} catch {
		return false;
	}
}
