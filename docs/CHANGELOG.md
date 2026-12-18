# Changelog

All notable changes to the kit are documented here. Breaking changes marked **BREAKING**.

## Unreleased

- **BREAKING**. Memory hooks require a regular `.claude/memory-kit.enabled` file.
  Run `/memory-kit:setup` once per working copy to activate an existing installation.
  Keep the original cache and handoffs. Legacy `.claude/state/` is left untouched.
- Hook state now lives in `.claude/memory-kit-state/`. Only known temporary files
  expire. Setup checks Git ignore rules and already tracked files.
- Session checkpoints retain the published handoff until the next close is verified.
  New filenames include a UTC timestamp and a unique ID.
- Startup and compaction share size checks. The six startup parts reserve room
  for recovery and can repack by line. Audits verify moves before pruning.
- The portable AGENTS skill and the plugin have separate installation instructions.

<a id="v860"></a>

## [8.6.0] — 2026-12-04 — memory and the secrets guard

**BREAKING.** The plugin now covers memory only. Takes effect in a new session after `claude plugin update
memory-kit@memory-kit`.

- **Kept:** the four memory layers (hot cache, session handoffs, knowledge base, rules), per-project folders,
  the SessionStart / PreCompact / SessionEnd hooks, the secrets guard, and the skills `close-session`,
  `memory-audit`, `setup` and `tour`.
- **Removed:** every other skill, hook, template and reference file, the plugin's agents and the `scripts/`
  folder. Files that `/memory-kit:setup` copied into your repository earlier stay yours and keep working as plain
  files; nothing is deleted from your repository.
- **Secrets guard:** default guards key files only (`*.pem`, `id_rsa*`, `*.p12`); `CMK_SECRETS_GUARD=all` adds env
  files, `CMK_SECRETS_GUARD=off` turns it off.

Earlier versions are available as git tags.
