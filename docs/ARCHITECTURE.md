# Claude Memory Kit — Architecture

> The memory layers, the hooks, the skills, the caps and why each exists. Read after the plugin's
> `context/identity.md` for depth.

## The two invariants

1. **User only talks. Agent captures, proposes, writes.** If a design asks the user to periodically open and edit
   memory files, it is wrong by definition.
2. **Every entry is dated.** A dated line can show its age; an undated one always looks current.

## Layer map (what lives where)

This document covers the optional plugin. The [portable skill](../skill/agent-memory-kit/SKILL.md)
has its own `AGENTS.md` and `.memory/` protocol. Choose a single writer per working tree.

A regular `.claude/memory-kit.enabled` marker in a real `.claude/` directory
enables memory hooks. Run `/memory-kit:setup` on new installations and once
on upgrade. Existing notes and legacy bookkeeping remain in place. The
plugin's working agreement travels through SessionStart. Host instructions
remain under the project's control. The secrets guard runs independently.

```
╔══════════════════════════════════════════════════════════════╗
║  SESSION ENTRY (injected by the plugin's session-start.py)   ║
║  ──────────────────────────────────────────────────────────  ║
║  1. context/identity.md — the working agreement (plugin)     ║
║  2. Memory nudges — ONLY when they fire                      ║
║       (the three MEMORY.md caps, session-headed blocks,      ║
║        stale file references)                                ║
║  3. Session stats — MEMORY.md size vs caps, projects,        ║
║       git state                                              ║
║  4. Published handoff and knowledge index path               ║
║  5. .claude/memory/MEMORY.md — cache and checkpoint          ║
║  6. knowledge/index.md — the catalog of deep memory          ║
                                                               ║
║  Profiles: startup/clear/fork → all six · compact → what     ║
║  compaction dropped · resume → 2 + 3 only                    ║
╠══════════════════════════════════════════════════════════════╣
║  ALSO IN CONTEXT (loaded by Claude Code itself)              ║
║  ──────────────────────────────────────────────────────────  ║
║  Project instructions       — supplied by the host           ║
║  .claude/rules/*.md         — unconditional or `paths:`-     ║
║                               scoped project rules           ║
║  (+ every model-invoked skill's `description`)               ║
╠══════════════════════════════════════════════════════════════╣
║  ON-TRIGGER (loaded when relevant)                           ║
║  ──────────────────────────────────────────────────────────  ║
║  skills/<task>/SKILL.md     — body loads only when invoked   ║
║  reference/*.md             — depth, read on demand          ║
║  knowledge/concepts/*.md    — deep reference articles        ║
║  projects/<active>/         — that project's OWN documents:  ║
║      README.md (the map) · BACKLOG.md · what the work adds   ║
╠══════════════════════════════════════════════════════════════╣
║  HANDOFFS (published pointer first)                          ║
║  ──────────────────────────────────────────────────────────  ║
║  context/handoffs/<topic>-YYYY-MM-DDTHHMMSSZ-<id>.md         ║
║      — one note per closed session                           ║
╠══════════════════════════════════════════════════════════════╣
║  SKILLS (all namespaced /memory-kit:<name>)                  ║
║  ──────────────────────────────────────────────────────────  ║
║  close-session    end-of-session AUDIT ritual + handoff      ║
║  memory-audit     cap-trip surgery on the hot cache          ║
║  setup · tour     adopt the kit here · walkthrough           ║
║                   (both user-invoked only)                   ║
╚══════════════════════════════════════════════════════════════╝
```

## What each layer is FOR (and is NOT)

### context/identity.md (in the plugin) — the working agreement
**Is:** how the agent works with memory here — the two invariants, the layer map, the caps, what needs a "yes", and
the pointer to `reference/`, so depth that costs nothing until opened can be found. Injected at session start and
after compaction; versioned with the plugin.
The project keeps its own instructions. This repository uses `AGENTS.md`.

### .claude/memory/MEMORY.md — hot cache
The header has three fields above the first separator. **Current state**
summarizes ongoing work. **Checkpoint** retains the scope, session ID and
next action while work is active or closing. **Last handoff** keeps the
previous verified path through interruptions. Entries below the separator
record short observations by scope and date. Read the cache directly if the
hook reports truncation.

### context/handoffs/*.md — session handoffs

Use one `<topic>-YYYY-MM-DDTHHMMSSZ-<id>.md` file per close. The cache's
published path selects the note. With a legacy header lacking a pointer,
startup compares UTC filename timestamps, accepting older date-only names
at midnight. Filename order breaks ties. Check ambiguous legacy notes with
the user. The hook skips templates, deferred audits and symlinked notes.
An active or closing checkpoint, a missing target or a conflicting dated file
triggers reconciliation against the actual work. Retain referenced or unique
notes. Ignored files may have no Git history.

### .claude/rules/*.md — rules
**Is:** mechanical constraints. "Don't use X", "Always check Y". Short, checkable, optionally `paths:`-scoped so a
rule loads only where it applies.
**Is not:** advice. Not judgment heuristics. Not raw facts (those are concepts).

### knowledge/concepts/*.md — deep reference
**Is:** facts + rationale, topic-oriented, one article per settled topic, listed in `knowledge/index.md`.
**Is not:** a workflow (that is a skill or a rule). Not date-tagged short notes (that is MEMORY.md).

### skills/<task>/SKILL.md (in the plugin) — skills
**Is:** a repeatable workflow invoked as `/memory-kit:<task>`. Only the `description` of a model-invoked skill sits in
context; the body loads on invoke. `setup` and `tour` are user-invoked only, so not even their description is loaded.
**Is not:** knowledge or rules. "Do these steps" → skill. "Always X" → rule. "What is X" → concept.

### projects/<name>/ — the work's own documents
**Is:** what the work produces for ONE client or product, and the only layer that is not memory. `README.md` — what
the project is plus **the map of where its documents live**. `BACKLOG.md` — tasks and their honest status. Anything
else (a `decisions-log.md`, notes, materials the user drops in) appears on first use.
**Is not:** memory — a dated pattern never lands here. Not shared knowledge: something true across every client is a
`knowledge/concepts/` article. **When the repository already has a `docs/`,** it stays where it is: the map repoints
to it, and the kit moves nothing.

## Date-tagging convention (load-bearing)

| Layer | Date placement |
|---|---|
| `.claude/memory/MEMORY.md` | `[YYYY-MM-DD]` prefix on every entry |
| `context/handoffs/<topic>-YYYY-MM-DDTHHMMSSZ-<id>.md` | UTC close time and session ID |
| `.claude/rules/*.md` | frontmatter `created:`, `last-reviewed:` |
| `knowledge/concepts/*.md` | frontmatter `updated:`, plus `[YYYY-MM-DD]` inline when appending |

Dates are what let the close ritual ask "did this come up on 3+ different days?" and what make a stale fact look
stale. Use local ISO dates for observations and UTC timestamps for handoff filenames. An entry without a date is a bug: fix it before
continuing.

## Why three caps on MEMORY.md (line count alone lies)

`MEMORY.md` is a HOT CACHE, not an archive. The `session-start.py` hook checks **three independent caps** and prompts
an audit when any trips:

| Cap | Threshold | Catches |
|---|---|---|
| Line count | 180 lines | the obvious "too many entries" case |
| Byte size | 32768 UTF-8 bytes | dense content that stays under the line cap |
| Longest line | 3000 chars | a single giant "chronicle" line |

In real long-running use a MEMORY.md packed **51.5 KB into 152 lines** — under a 180-line cap, yet unreadable,
because content densified into ever-longer lines. The byte and longest-line caps catch what the line count cannot.

Both hooks use `hooks/lib/memory_limits.py` and the same environment overrides.
Count unterminated lines and CRLF bytes. A value exactly at the limit is valid.

**Session-headed blocks.** The same chronicle can grow below the header as blocks headed by a session or a date
(`### s66 (2026-09-25) — …`, `## Findings [2026-05-04] — …`). The hook flags them — a nudge, never a block; a tag in
parentheses on a topic heading (`Engine track (s37, …)`) is provenance and left alone. `/memory-kit:memory-audit`
plans to at most ~60 % of the byte cap, because an audit that stops "just under" is undone within days.

## Promotion and recovery

1. Capture one observation per scoped fact. Store its actual dates in the
   prefix and `seen:` list. Count distinct dates in that scope. A date range
   gives no evidence about intermediate days.
2. Review patterns observed on at least three dates. Ask before promoting.
   Write the agreed destination and any index row, read both back and only
   then prune the source. On retry complete missing writes and report conflicts.
3. An audit starts with a proposal. A refusal leaves the workspace unchanged
   unless the user separately requests saving the plan.

## The audit ritual (mechanics of /memory-kit:close-session)

1. Record a closing checkpoint, including the intended unique handoff path.
2. Capture and review dated patterns. Check any approved moves as above.
3. Write the handoff from `HANDOFF-TEMPLATE.md`. Verify scope, ID, completion
   and the first action against the working tree.
4. Publish the path and closed checkpoint together in the header. Check the
   resulting link. An interrupted close reuses the same ID and draft.

## Many projects

Read the selected project's own map, backlog and notes. Mark reusable facts
`shared`. Keep client-specific documents in `projects/<name>/` and scope
project rules using `paths:`. The cache is visible across this repository.
Use separate repositories for contexts that require isolation.

## Hooks (automatic, no user action)

Four hooks, declared in the plugin's `hooks/hooks.json` — nothing to wire in your settings.

- **session-start.py** — injects the working agreement, the nudges that fire, session stats, THE HOT CACHE ITSELF,
  the published handoff and the knowledge index or its path, with a profile per `source` (see the layer map). In a repository that
  never ran `/memory-kit:setup` it injects one pointer line and writes nothing — a plugin can be installed user-wide
  and must not scaffold uninvited. It runs `hooks/lib/stale-refs.py` to check that file paths mentioned in AGENTS.md
  and MEMORY.md still exist: a stale belief that looks current is the commonest memory failure.
- **pre-compact.sh** — a MANUAL `/compact` waits until MEMORY.md is BOTH fresh AND inside all three caps. An AUTOMATIC
  compaction is never blocked: Claude Code would skip a proactive one, and on a context-limit recovery blocking fails
  the user's request. Over unsaved memory it writes `.claude/memory-kit-state/compact-unsaved`, and the next context
  (`source: compact`) opens with a loud "save memory now".
- **guard-secrets.py** — PreToolUse(Read|Edit|Write|Bash): blocks a read or write of a private key or certificate
  (`*.pem`, `id_rsa*`, `*.p12`) by a file tool, or by a shell command that names one in its argv, an inline script or
  a redirection, found by a shell-aware parser (`hooks/lib/cmdparse.py`). `CMK_SECRETS_GUARD=all` adds env files;
  `CMK_SECRETS_GUARD=off` turns it off. Why a hook and not a `Read` deny rule: a deny on env files makes Claude Code's
  static check ask on harmless commands in some repositories. An internal error becomes an explicit "ask", and
  `"onFailure": "block"` blocks the call when the hook crashes or times out.
- **session-end.sh** — one timestamp line, adopted repositories only. Plugin SessionEnd hooks share a 1.5-second
  budget, so the script stays well inside it.

State writes go through `hooks/lib/statefs.py` and `hooks/lib/state.sh`: never through a symlink, never outside the
project. Each hook's tests (`hooks/tests/`) run it through the exact command string in `hooks.json`.

### Injection in parts

The six configured commands produce numbered parts of up to 9,500 UTF-16
units each before their headers. Only part 1 writes bookkeeping. Every part
must see the same inputs during startup. The full profile reserves room for
the handoff opening and index path before filling the cache and index sections.
The handoff body uses up to 6,000 units. The overall default budget is 48,000.
The hook packs by heading, retries by line when needed and marks split lines.
If six parts still cannot carry the configured budget, the last part reports
overflow. Read omitted files directly. The unsplit command is for diagnosis.
Test actual transport with all six `--part` outputs.

## Privacy

No hook opens a network connection; there is no server, account or telemetry. The kit reads the repository you work
in and writes only in an adopted one: the memory layers and `.claude/memory-kit-state/`. Only known logs and compact markers expire after 30 days. Setup proposes Git exclusions for personal files. Review already tracked paths and publishing permissions separately.
Claude Code sends what it reads, memory included, to the model, as with any file in the conversation. Details:
[`PRIVACY.md`](../PRIVACY.md).

## Plugin host

The hooks described here run in Claude Code. Each plugin feature — injection at session start, the
PreCompact block, the secrets guard — is a Claude Code hook, and the skills and `${CLAUDE_PLUGIN_ROOT}` paths follow
the Claude Code plugin format. The memory content is plain Markdown in your repository, so any tool can read it; the
kit makes no promise about a tool it does not run in.

## What's NOT in the architecture (by design)

- **`context/next-session-prompt.md`** — a single rolling "where we left off" file; retired because a stale copy looks
  identical to a fresh one (one carried phantom "open" items for 35 days). Replaced by per-session handoffs, where the
  date in each name shows its age.
- **`daily/` + `/close-day`** — a per-day journal: days went unclosed and the record grew holes. Retired; the close
  ritual covers the same ground per session.
- **`experiences/` + `promote-patterns.py`** — a staging layer and a background 3×-detection script; replaced by the
  audit ritual.
- **`playbooks/`, `wisdom/`, `lessons/`, `knowledge/connections/`, `knowledge/meetings/`** — layers nobody filled, or
  synonyms of existing ones; collapsed into `knowledge/concepts/`.
- **Trigger keyword tables in project instructions** — Claude invokes skills from their `description`; no hand-kept routing.
- **Automatic rule generation** — rules are user-approved only, never auto-written.
- **Other hosts** — manifests for other agents were removed in 8.0: each enforced a different subset of the
  guarantees. Still in git history (tag `v7.3.0`).

## Related

- `README.md` — what the kit is and how to install it (repo root)
- `plugins/memory-kit/README.md` — every hook, limit and knob
- `plugins/memory-kit/context/identity.md` — the working agreement for full starts and compaction
- `plugins/memory-kit/skills/close-session/SKILL.md` — the full end-of-session ritual
- `plugins/memory-kit/reference/` — adoption, doc governance, the decisions log
- `docs/CHANGELOG.md` — version history
- Anthropic docs: `code.claude.com/docs/en/skills`, `code.claude.com/docs/en/memory`, `code.claude.com/docs/en/hooks`
