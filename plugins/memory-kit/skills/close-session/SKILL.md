---
name: close-session
description: End-of-session ritual — audit today's patterns against accumulated memory, propose promotions, refresh MEMORY.md, and write the session handoff. Use for "/memory-kit:close-session" or requests in any language to finish the session, such as "close the session", "we're done for today" or "wrap up".
allowed-tools: Read, Grep, Glob, Edit(.claude/memory/**), Edit(context/handoffs/**), Edit(knowledge/**)
---

# /close-session — the end-of-session ritual

Use this procedure in a project enabled by `.claude/memory-kit.enabled`.
For inspection only, report without writing. Respect project-specific close
steps and any user constraints. Preserve the checkpoint and publication order.

Before editing, check the project scope, working tree and current header in
`.claude/memory/MEMORY.md`. Coordinate a single writer. Reconcile interrupted
work with the user. Reuse its session ID and intended path on retry. For a new
close choose the current UTC time and a unique alphanumeric session ID. Record
`**Checkpoint:** closing <scope> <id> <intended handoff path> <next action>`
above the first `---`. Keep the previously published **Last handoff** intact.
If this session already closed, verify the result and stop.

## Step 1 — Capture what's new
Scan this session for observations worth keeping. Append each to `.claude/memory/MEMORY.md`
as a entry of the form `[YYYY-MM-DD] [scope] fact` on one line. Short, scannable, no essays (long rationale
belongs in a concept article, step 2).
- **File each line under a TOPIC heading** of the patterns section (clients, process, tools,
  the domain…) — create the topic if none fits. Never open a heading named after the
  session or the date (`### s66 (2026-09-25)`, `## Session 65 wrap`): the date lives in each
  line's prefix, the session narrative lives in the handoff (step 3). The SessionStart hook
  flags such headings.
- Use a project key, or `shared` only for facts that apply across projects.
  Merge identical facts in the same scope. Retain the initial prefix date and
  list all observed dates once, e.g. `seen: 2026-10-01, 2026-10-06, 2026-10-08`.
  Preserve separate facts under a common topic. Record changed facts separately.
  Count actual observations only. A range does not establish a third observation.
- Check `AGENTS.md` and applicable project rules for duplicates. Link to the
  source of volatile values such as prices and configuration settings.

## Step 2 — Audit & promote (the valuable part)
Read the date-tagged entries in MEMORY.md. Look for repetition: **did this pattern appear on
3+ distinct observed dates in one scope?** Surface qualifying candidates, be specific: "noticed [date], [date], [date] you
said X — codify as a rule or a concept article?"
- With explicit approval, write `knowledge/concepts/<topic>.md` (facts + rationale; frontmatter as
  `knowledge/index.md` describes it) or `.claude/rules/<name>.md` (mechanical always/never
  constraint, promoted once it has repeated on 3 dates or on a user's explicit correction). Update
  `knowledge/index.md` (one line per concept).
- Keep client-specific facts local. Obtain explicit approval before every promotion.
  Reopen and verify the destination and its index entry before pruning the cache.
  On retry, compare existing content and complete only missing writes. A conflict
  requires review. Leave declined candidates in place.
- Writing a fact into a second place? `reference/doc-governance.md` — one home per fact, and when
  a fact changes you grep its restatements in the same pass. A decision about a project (a
  client's choice, a direction taken) goes to the ledger instead — `projects/<name>/decisions-log.md`,
  format in `reference/decisions-log.md`. A task, a research finding or a client document is NOT
  memory: it belongs in that project's folder, per the map in its `README.md`.

## Step 3 — Write and verify the handoff

Use `context/handoffs/HANDOFF-TEMPLATE.md` if present or the plugin's
`templates/HANDOFF-TEMPLATE.md`. Save to the recorded
`context/handoffs/<topic>-YYYY-MM-DDTHHMMSSZ-<id>.md` with the UTC close time.
Use exclusive creation for a new file. On collision check scope and ID. Never
overwrite another session. Compare any interrupted draft to the working tree,
complete it and verify the saved path, scope, ID, results and opening action.

Keep the note near 4,000 characters. Put the first action and required checks
at the start of a `## Opening` section. The hook favors that section within
the remaining budget, up to 6,000 UTF-16 units. Retain older notes that carry
unique information or live references. Deletion requires separate approval.

## Step 4 — Publish the header

After verification, replace the three fields above the first separator in
one edit. Keep a short dated **Current state**, set `**Checkpoint:** closed`
and set **Last handoff** to the exact relative path in backticks. Read back the
header and its target. Report the result and any unfinished steps. If interrupted
before publication, the previous pointer and closing checkpoint guide recovery.
A project can run the date review once per day if its own close procedure says so.

## Also check (30 seconds)
- **Backlogs:** `projects/*/BACKLOG.md` task statuses reflect today's reality — a `DONE`
  nobody verified is still `IN PROGRESS`.
- **Project map:** anything you wrote today into a project folder is a row in that project's
  `README.md` map, and the map's `Last verified` is today's date.
- **Caps**. Check the configured limits. Defaults are 180 lines, 32768 UTF-8
  bytes and 3000 characters per line. Propose a separate audit for overflow.
- Start the close while there is room for the complete sequence. SessionEnd only
  logs a timestamp. Automatic compaction may interrupt a close.
