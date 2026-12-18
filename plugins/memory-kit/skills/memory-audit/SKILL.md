---
name: memory-audit
description: Audit MEMORY.md against the memory discipline — oversized sections, settled multi-session patterns that belong in knowledge/concepts/, session-headed chronicle blocks, restated rules, copied numbers, stale entries. Produces a move plan as a table for approval, then verifies each approved move before pruning its source. Use when the SessionStart hook reports a tripped cap or session-headed blocks, when PreCompact blocks on an oversized cache, or for "/memory-kit:memory-audit" and requests in any language such as "audit memory", "check memory" or "clean up memory". Refuses only when no cap is tripped, no session block is flagged AND no settled-pattern candidate exists.
allowed-tools: Read, Grep, Glob, Edit(.claude/memory/**), Edit(knowledge/**)
---

# Memory audit — the surgical one-file pass

This is the **cap-trip response**, not the daily ritual. `/memory-kit:close-session` runs every
session and captures; this runs when the hot cache has actually outgrown itself and something
must LEAVE it. Keeping them separate is the point: a daily ritual that also has to do surgery
becomes a ritual people skip.

**Always pause for approval before writing.** A declined plan or a read-only request changes
nothing. Confirm the marker `.claude/memory-kit.enabled` before applying changes.
Count actual distinct observation dates for the same fact and scope. Deduplicate prefix
and `seen:` dates. A range proves no intervening dates. Preserve project boundaries.

## Inputs

- `.claude/memory/MEMORY.md` — read in full.
- `knowledge/concepts/*.md` — filenames + first 5 lines, for duplicate detection (the directory
  may not exist yet; the first move creates it).
- `context/handoffs/` — check for a durable copy before proposing a deletion.
- The newest `context/audits/memory-audit-deferred-*.md`, if one exists — the candidates the
  previous audit left; start from them.

## Step 1 — classify every section

Scan by `## ` heading (and `###` inside a long section). For each, count lines and mark exactly
one action. Also read the project's `AGENTS.md` if present, the `.claude/rules/*.md` without `paths:` and
the plugin's `reference/` titles — you need them for `restates-rule`.

| Mark | When |
|---|---|
| `move (create)` | a settled pattern (confirmed on 3+ distinct dates) with >25 lines of reference detail |
| `move (merge)` | same, but a concept article on the topic already exists |
| `session-block` | the heading names a session or a date, not a topic (`### s66 (2026-09-25)`, `## Session 65 wrap`, `## Findings [date] — …`; the SessionStart hook flags these) → dissolve by topic: each settled lesson → one line under its topic heading or a concept; the rest → drop |
| `drop` | a session narrative with a verified durable copy. Preserve any unique facts |
| `restates-rule` | the entry says what `AGENTS.md`, an applicable rule or a `reference/` file already says → drop, or one pointer line if the link is not obvious. Verify that the source is available to the next session |
| `point to SSOT` | a derivable number — price, count, version, limit — whose source of truth lives elsewhere (a price table in code, a config, a vendor page) → replace the value with a pointer to that source (`reference/doc-governance.md` R1). A copied number outlives the thing it described |
| `update in-place` | stale: names a deleted file, a closed ticket, a superseded decision |
| `simplify` | true and useful, but three times longer than it needs to be |
| `keep` | earns its lines |

## Step 2 — the move plan (a table, never prose)

| # | Section | Lines | Action | Target | Reason |
|---|---|---|---|---|---|
| 1 | … | N | move / merge / session-block / drop / restates-rule / point to SSOT / simplify / keep | `knowledge/concepts/<slug>.md` or — | … |

Close the table with: estimated line savings, and the projected line/byte count afterwards
against the active caps (defaults of 180 lines, 32768 UTF-8 bytes and 3000 characters per line). **Target well below the caps — at
most ~60 % of the byte cap (≈ 20 KB).** A cache audited to «just under» refills past the cap
within days: the cap works as a fill line, not a ceiling. If the plan does not reach the target,
say which sections keep it above and why they earn their bytes.

## Step 3 — PAUSE

Print the plan and ask for approval. Wait for an explicit yes or edits. No writes before that.

## Step 4 — apply and verify one approved move at a time

For each approved row compare the source, destination and index against the plan.
If interrupted, reuse an existing matching destination and complete a missing index row
once. A conflict or missing source with no verified destination requires review. Stop
that move and report it. Keep the original text until the saved destination and index
have both been read back and checked for the correct fact, scope and dates.

- **move (create):** write `knowledge/concepts/<slug>.md` with frontmatter matching
  the format in `knowledge/index.md`, then add its one-line entry to that index in the same pass.
- **move (merge):** put the fact INTO the body of the article's topic section, with a short date tag
  (`[since YYYY-MM-DD]`); preserve the underlying observations and any unique evidence.
  Never append a dated «From MEMORY.md» block at the end — appended blocks turn an article into a log nobody can
  read as current truth. Never duplicate a section that already says the same thing.
- **in MEMORY.md:** replace the moved section with a one-line pointer plus a one-line teaser.
  A move without a pointer orphans the content — that is the failure this audit exists to prevent.
- **drop:** verify another durable copy first. Preserve unique or referenced material.
- **session-block:** put each surviving lesson under its topic heading (create the topic heading
  if none fits), then delete the session heading and the rest of its block.
- **restates-rule / point to SSOT:** delete the copy; where a reader would not find the source
  unaided, leave one line naming the file (and the symbol or section) that holds it.

## Step 5 — verify the header and report

Preserve **Checkpoint** and **Last handoff**. Update **Current state** only if approved.
Report before and after counts and list verified, pending and skipped rows.
Save declined candidates only with separate explicit permission, in
`context/audits/memory-audit-deferred-YYYY-MM-DD.md`. Deduplicate any existing entries.
Otherwise leave the plan in the conversation.

## Refuse when

- No cap is tripped, no session-headed block is flagged AND no settled-pattern candidate exists →
  say "no audit needed" and stop. A SINGLE tripped cap or flagged block is reason enough to
  proceed (a 3001-character line exceeds the default limit).
- The user declines the plan → stop without writing.

## Anti-patterns

- Writing anything before the approval.
- Creating a new concept when a keyword grep matches an existing one — merge bias broken.
- Promoting a session CHRONICLE into a knowledge article. Concepts hold settled patterns;
  narrative belongs to handoffs, and the action for it here is `drop`.
- Stopping at «just under the cap». The next few sessions refill it; aim for the ~60 % target.
- Keeping a rule «as a reminder». If the always-loaded layer already says it, memory repeating
  it is how two versions of one rule start to disagree.
- Burying the plan in prose. The table is what makes it reviewable in ten seconds.
