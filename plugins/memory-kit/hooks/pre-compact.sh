#!/bin/bash
# PreCompact hook — makes sure memory is saved around a compaction, without ever breaking one.
#
# Memory counts as saved when MEMORY.md was written < 2 min ago AND sits inside all three caps
# (see lib/memory_limits.py). When it is not:
#   trigger "manual" (/compact)  → {"decision": "block", "reason": …}: the agent saves, the user
#                                  runs /compact again.
#   trigger "auto" (or missing)  → ALLOW, and write .claude/memory-kit-state/compact-unsaved (one line:
#                                  "<date> <time>\t<stale|over-cap>"). Blocking an auto compaction either skips
#                                  it (proactive) or FAILS the current request (recovery from a
#                                  context-limit error) — code.claude.com/docs/en/hooks §PreCompact,
#                                  read 2026-10-22. session-start.py, on source "compact", then puts a
#                                  loud "save MEMORY.md now" line at the head of the memory section and
#                                  clears the marker (7.3).
# Saved memory → allow, and an old marker is removed (it would describe a compaction that is over).
#
# v6: paths are the PROJECT's (a plugin can be installed user-wide, so $CLAUDE_PROJECT_DIR is
# the only correct root), an unadopted repository is never blocked, and the reason names the
# namespaced skill.

PROJECT_DIR="${CLAUDE_PROJECT_DIR:-$PWD}"
STATE_DIR="$PROJECT_DIR/.claude/memory-kit-state"
MEMORY_FILE="$PROJECT_DIR/.claude/memory/MEMORY.md"

INPUT=$(cat)

# shellcheck source=lib/state.sh
. "${CLAUDE_PLUGIN_ROOT:-$(dirname "$0")/..}/hooks/lib/state.sh"
cmk_adopted || { echo '{}'; exit 0; }
LOG="$STATE_DIR/hook.log"
MARKER="$STATE_DIR/compact-unsaved"
# session-start's copy of the previous marker, for its read-only parts of THAT run only: removed before every
# compaction, so the SessionStart after this one never repeats an earlier warning (7.3 r2).
SEEN="$STATE_DIR/compact-unsaved-seen"
# One parse: "<session_id> <trigger>"; anything unreadable is "unknown auto" (never block blind).
read -r SESSION_ID TRIGGER <<< "$(printf '%s' "$INPUT" | python3 -c '
import json, sys
try:
    d = json.load(sys.stdin)
    d = d if isinstance(d, dict) else {}
except Exception:
    d = {}
sid = "".join(c for c in str(d.get("session_id") or "") if c.isalnum() or c in "_-") or "unknown"
print(sid, "manual" if d.get("trigger") == "manual" else "auto")
' 2>/dev/null)"
SESSION_ID=$(printf '%s' "$SESSION_ID" | tr -cd 'a-zA-Z0-9_-')
[ -z "$SESSION_ID" ] && SESSION_ID="unknown"
[ "$TRIGGER" = "manual" ] || TRIGGER="auto"
cmk_state_append "$LOG" "[$(date '+%H:%M:%S')] PRE-COMPACT ($TRIGGER) triggered for session $SESSION_ID"
cmk_state_remove "$SEEN"

LIMITS="${CLAUDE_PLUGIN_ROOT:-$(dirname "$0")/..}/hooks/lib/memory_limits.py"
IFS=$'\t' read -r MEMORY_LINES MEMORY_MTIME CAPS OVER <<< "$(python3 "$LIMITS" "$MEMORY_FILE")"
MEMORY_AGE="unknown"
FRESH=0
if [ "${MEMORY_MTIME:-0}" -gt 0 ]; then
    AGE_SECONDS=$(( $(date +%s) - MEMORY_MTIME ))
    [ "$AGE_SECONDS" -ge 0 ] && [ "$AGE_SECONDS" -lt 120 ] && FRESH=1
    MEMORY_AGE="$((AGE_SECONDS / 60)) min ago"
fi

if [ "$FRESH" -eq 1 ] && [ -z "$OVER" ]; then
    cmk_state_append "$LOG" "[$(date '+%H:%M:%S')] MEMORY.md fresh (${AGE_SECONDS}s, ${MEMORY_LINES} lines) — allowing compact"
    cmk_state_remove "$MARKER"
    echo '{}'
    exit 0
fi

if [ -n "$OVER" ]; then
    # Fresh or not, an oversized cache must be pruned, not merely refreshed.
    CODE="over-cap"
    PROBLEM="your hot cache is OVER its caps (${OVER}) — last updated ${MEMORY_AGE}"
    STEP1="Propose /memory-kit:memory-audit. With approval, verify destinations and indexes before pruning to ${CAPS}."
else
    CODE="stale"
    PROBLEM="your memory files are stale (MEMORY.md: ${MEMORY_LINES} lines, last updated ${MEMORY_AGE})"
    STEP1="For authorized changes, update the active checkpoint and scoped dates in .claude/memory/MEMORY.md. Limits are ${CAPS}."
fi

if [ "$TRIGGER" != "manual" ]; then
    # Never block an auto compaction (see the header): leave the marker for the SessionStart that follows.
    # One line of a strict format: session-start reads it back into the model's context and accepts nothing else.
    cmk_state_replace "$MARKER" "$(date '+%Y-%m-%d %H:%M:%S')"$'\t'"${CODE}"
    cmk_state_append "$LOG" "[$(date '+%H:%M:%S')] ALLOWING auto compact over unsaved memory — ${PROBLEM}; marker written"
    echo '{}'
    exit 0
fi

cmk_state_append "$LOG" "[$(date '+%H:%M:%S')] BLOCKING compact — ${PROBLEM}"

cat << HOOKJSON
{
  "decision": "block",
  "reason": "Manual compaction paused because ${PROBLEM}. ${STEP1} Preserve the published handoff until /memory-kit:close-session. For a read-only request report the gap without writing."
}
HOOKJSON
