---
name: agent-memory-kit
description: Set up or migrate Agent Memory Kit in a repository, or use its .memory/ protocol to resume a session and record progress, decisions, or evidence. Use for repository-local project memory organized around AGENTS.md and .memory/.
metadata:
  author: himikk
  author-url: https://github.com/himikk
---

# Agent Memory Kit

Identify the target repository root and read its applicable agent instructions.
Inspect hidden paths for existing instructions and history. For an inspection,
report or migration inventory, read the relevant files and stop without writing
to the target. Open a journal only when starting authorized changes.

Write skill instructions, prompts, documentation and additions to `AGENTS.md` in
English. This includes the project description and any instructions added during
migration. Preserve the existing text of `AGENTS.md`. Journal entries may use any
language. Keep the template's English section headings.

## Use an existing kit

Read the target's `.memory/PROTOCOL.md`. Follow its startup, progress and
session-end rules using its templates. Look for unfinished work before starting
a writer. Check the actual files against the relevant `Resume Point` and confirm
recovery with the user. Reuse that journal, including after a partial close.

## Set up a clean project

Use the [bundled starter](assets/template/AGENTS.md). Set `starter` to the absolute path of `assets/template/` next to this skill and `project_root` to the target root. After checking that the target has no existing agent instructions or agent history, copy the starter with:

```bash
test -f "$starter/AGENTS.md" && test -f "$starter/.memory/PROTOCOL.md" &&
  test -d "$project_root" &&
  test ! -e "$project_root/AGENTS.md" && test ! -L "$project_root/AGENTS.md" &&
  test ! -e "$project_root/CLAUDE.md" && test ! -L "$project_root/CLAUDE.md" &&
  test ! -e "$project_root/GEMINI.md" && test ! -L "$project_root/GEMINI.md" &&
  test ! -e "$project_root/.memory" && test ! -L "$project_root/.memory" &&
  cp -R "$starter/." "$project_root/"
```

Read the installed `.memory/PROTOCOL.md` and open the setup journal before editing the project profile. Fill `AGENTS.md` → `## Project` from the target's actual purpose, stack, and commands. Set dates and update `STATE.md` and `PLAN.md` with the observed state and agreed goals. Keep the setup journal current through closure. Verify that `AGENTS.md` points to the installed protocol and that the state and plan describe the target.

For a Git repository, add `/.memory/` and `/AGENTS.md` to its root `.gitignore`
by default during authorized setup. Follow the protocol's Git instructions
and preserve the repository's existing rules and tracking decisions.

## Migrate a project with existing instructions or history

Read the [migration note](assets/template/.memory/notes/migrating-existing-project.md). Inventory the current instructions and history, including any partial `.memory/` tree. Use a temporary copy of the bundled starter to stage a selective merge.

If the target already has `AGENTS.md`, edit it in place. Add only the missing
pointer to `.memory/PROTOCOL.md` and the missing memory invariants from the
bundled starter. Keep the existing text and sections in place, and verify in the
diff that this edit only adds those instructions. Use the starter `AGENTS.md`
when the target has no such file.

Preserve other tools' existing files unless the user requests consolidation.
Reconcile conflicts with the user where needed, keep historical records available
through the legacy index, and use the adopted protocol to record the migration.
Apply the protocol's Git rule for newly local memory during authorized migration.
