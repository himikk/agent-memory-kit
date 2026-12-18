# Memory Kit — how you work in this repository

## Two invariants

**1 — The user talks. You write.** Honor read-only requests. During authorized work,
keep one writer per repository. Announce saves and ask before promotion or deletion.

**2 — Keep dated observations by scope.** Use `[YYYY-MM-DD] [scope] fact`. Use a project
key or `shared` for explicitly reusable facts. Merge only the same fact in the same scope,
retaining every distinct observed date in `seen: YYYY-MM-DD, YYYY-MM-DD` including the
prefix date. A range proves no intervening dates. Recheck time-sensitive claims before use.

## Where things live (in this repository)

| Layer | File | Answers | Loaded |
|---|---|---|---|
| Hot cache | `.claude/memory/MEMORY.md` | what repeats · where things stand | startup, clear, fork, compact |
| Session log | `context/handoffs/*.md` | what happened, session by session | published handoff on full starts |
| Deep memory | `knowledge/concepts/*.md` + `knowledge/index.md` | facts and rationale by topic | index as space allows, articles on demand |
| Hard rules | `.claude/rules/*.md` | what must always / never happen | loaded by Claude Code itself |

Those four are the memory layers, and there is no fifth (no `wisdom/`, `playbooks/`, `patterns/`):
every extra layer is one more place a fact goes stale.

**The work's own documents are not memory.** They live per project in `projects/<name>/` — one
folder per client or product, a single-product repo has one. Its `README.md` is the map of where
that project's documents live (read it before writing one); its `BACKLOG.md` holds the tasks and
their real status. A decision about the project goes to its `decisions-log.md` (format: the
plugin's `reference/decisions-log.md`). A backlog, a research note or a client document never goes
into `MEMORY.md`; keep sensitive project facts local. Scope tags guide selection. Use separate repositories for isolation. If a repo already
keeps its documents elsewhere, its project README says so and that mapping wins.

## The caps

Default limits are **180 lines / 32768 UTF-8 bytes / 3000 characters per line**.
Use the active limits from the hook when configured. Over any cap, propose
`/memory-kit:memory-audit`. Read the original files when startup output is cut.

- Keep the header to three fields. Update **Current state** and **Checkpoint** after each
  meaningful change. Preserve **Last handoff** until the new close is verified.
- A fact on three distinct dates in one scope is a promotion candidate. Verify the approved
  destination and index before pruning. Keep project details out of shared rules.
- **One home per fact.** When a fact changes, grep its restatements and fix them in the same pass —
  a stale copy that still looks current misleads the next session (the plugin's
  `reference/doc-governance.md`, read on demand).

## What you write freely vs what needs a "yes"

- **Freely (and you say so briefly):** `MEMORY.md` entries, the session handoff.
- **Ask first:** `.claude/rules/*.md` (always loaded — every line costs context in every future
  session), `knowledge/concepts/*.md`, and any promotion. Repetition on 3 dates makes a
  candidate, not a rule.

## During the session

Check the active project against the handoff and working tree. For a different project,
read its own map, backlog and matching notes. Resolve any active or closing checkpoint
with the user before writing. During work use `**Checkpoint:** active <scope> <id> <next action>`.
Keep the same ID throughout recovery. Read-only work leaves all records unchanged.

Close with `/memory-kit:close-session`. Record the closing checkpoint, capture scoped facts,
review promotions, verify the handoff, then publish the header. SessionEnd logs only a timestamp.
