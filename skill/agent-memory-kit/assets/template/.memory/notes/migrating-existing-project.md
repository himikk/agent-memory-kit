# Migrating a project that already has agent history

How to adopt `.memory/` in a repository that already carries instructions, notes and
handoffs from previous agents. Principle: **do not import history — draw a line.**
The system's value is that startup reads a small volume; a bulk import destroys
exactly that.

## 1. Inventory (one session, read-only)

Collect every file agents read: `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`,
`.cursor/rules/*`, `.github/copilot-instructions.md`, `.claude/commands`, `docs/`,
`README`, `CONTRIBUTING`, old handoff files, scattered notes. For each record:
current / stale / duplicate / historical rationale.

## 2. Resolve conflicts

In a repository touched by several agents the "history" is often several
incompatible rule sets: different build commands, styles, prohibitions. The main
output of the inventory is a list of conflicts and proposed sources of truth.
After the migration is authorized and the target memory initialized, record
agreed conflict resolutions in an ADR. Check for an active plugin or another
writer before adopting this protocol. Preserve its files and agree on ownership.

## 3. Bootstrap without overwriting

Do not run the new-project `cp -R template/. ...` command in an existing repository:
it overwrites same-named files, including `AGENTS.md`. Copy the starter into a new
temporary directory instead, then merge files selectively into the repository.
Write additions to `AGENTS.md` in English, even when its existing text uses another
language. Preserve the existing wording.

- For an existing `AGENTS.md`, add only the missing protocol pointer and memory
  invariants from the starter. Check the diff. The size limit applies to the
  inserted instructions, leaving the host's own text and sections intact.
- If missing, use the starter's `AGENTS.md` and fill in the project details.
- Keep existing tool files, links and hooks in place during minimal adoption.
  If the user requests consolidation, reconcile unique rules in English, verify
  the merged instructions and record the reason before removing duplicates.
  The kit creates no compatibility symlinks.
- When upgrading a plan, assign stable stage-prefixed IDs. Link verified results
  and list those IDs in new indexed proof. Flag unverifiable tasks for review.
  Preserve historical journals and use the legacy recovery rules in the protocol.

## 4. Sort what is true now into the layers

| Existing material | Destination |
|---|---|
| current conventions, stack, commands | existing sections in `AGENTS.md` or linked documentation |
| what we are doing now | `PLAN.md` — one stage, not the whole backlog; the rest stays in issues |
| where we are | `STATE.md` — written after the inventory |
| why it is so (active decisions) | ADR — only decisions that will be relitigated; no backfill |
| how we got here | `journal/` — only from the adoption day; old logs are not imported |
| proof | `evidence/` — only for tasks done after adoption |

## 5. Legacy index

Keep one indexed file, `notes/legacy-sources.md`: `source → status (authoritative / merged
into X / superseded / historical) → where it lives`. Record superseded status in the index.
Keep historical documents intact and link the index from `STATE.md`.

## Do not

- copy old journals or chats into `journal/` — they drown the startup read and break
  "one fact, one place";
- write ADRs retroactively for every historical decision — only for those that drive
  today's code;
- translate the old documentation wholesale during migration — translate on touch;
- reconstruct the chronology from guesses. Use existing history where available.

## Shape of the work

Adoption is stage 0 of the new system: `PLAN.md` with "inventory → merge
instructions → legacy index → first canon in an ADR", a journal from that day, and
`STATE.md` filled after the inventory.
