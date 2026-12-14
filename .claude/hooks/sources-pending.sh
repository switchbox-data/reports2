#!/usr/bin/env bash
# Claude Code SessionStart hook: tell the agent when Zotero items are waiting for ingest.
# Prints {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "..."}} when something
# is waiting, and nothing otherwise (no credentials, Zotero unreachable, nothing waiting, or any error).
# Always exits 0, so it can never block a session.
timeout 2 cat >/dev/null 2>&1
cd "$(dirname "$0")/../.." || exit 0
out=""
if command -v uv >/dev/null 2>&1 && [[ -x .venv/bin/python ]]; then
  # --no-sync: a stale .venv must not start a dependency sync, which outlasts the timeout.
  out=$(timeout 15 uv run --no-sync python -m lib.sources.cli pending --hook </dev/null 2>/dev/null)
fi
if [[ $out == \{* ]]; then
  printf '%s\n' "$out"
fi
exit 0
