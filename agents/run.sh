#!/bin/zsh
# Run one agent headless with Claude Code:  agents/run.sh scraper|eyes
# (Eyes is the clipping agent; its tools are in the clipper package.)
#
# The agent may only run its own tool commands (uv run python -m <agent tool> ...);
# anything else is refused without asking (permission mode dontAsk). Output goes
# to data/logs/. launchd calls this script; you can also run it by hand.

set -euo pipefail
cd "${0:A:h}/.."

agent="${1:-}"
case "$agent" in
  eyes) tool="clipper.agent"; extra=("Read(./data/**)") ;;
  scraper) tool="scraper.agent"; extra=() ;;
  *) print -u2 "usage: agents/run.sh scraper|eyes"; exit 2 ;;
esac

export PATH="/opt/homebrew/bin:$HOME/.local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
# Clipping one source takes 15-25 minutes; Claude Code's Bash tool stops commands after 2 (at most 10) by default.
export BASH_DEFAULT_TIMEOUT_MS=7200000 BASH_MAX_TIMEOUT_MS=7200000
mkdir -p data/logs
log="data/logs/${agent}-$(date +%Y%m%d-%H%M%S).json"

# One run at a time per agent.
lock="data/logs/${agent}.lock"
if ! mkdir "$lock" 2>/dev/null; then
  print -u2 "$agent is already running (remove $lock if it is stale)"
  exit 0
fi
trap 'rmdir "$lock"' EXIT

claude -p "Run the $agent now: follow your instructions from the first step to the last." \
  --agent "$agent" \
  --tools "Bash,Read" \
  --allowedTools "Bash(uv run python -m $tool *)" "${extra[@]}" \
  --permission-mode dontAsk \
  --no-session-persistence \
  --output-format json \
  > "$log" 2>&1 || print -u2 "$agent exited with an error; see $log"

print "$agent finished; log: $log"
