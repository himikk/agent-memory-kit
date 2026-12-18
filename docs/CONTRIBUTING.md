# Contributing to the Claude Code plugin

This guide covers `plugins/memory-kit/`. Load the checkout's local `AGENTS.md`
for repository instructions. On a fresh checkout, follow the setup in the
[repository README](../README.md).

## Ways to contribute

- **Report a bug** — open an issue with steps to reproduce
- **Propose a feature** — open an issue describing the use case before writing code
- **Improve docs** — PRs for `README.md`, `docs/ARCHITECTURE.md`, the plugin's `context/identity.md`, or any `plugins/memory-kit/skills/<task>/SKILL.md` are welcome
- **Share a pattern** — open a discussion if you've found a memory or rules pattern that works well across projects

## The load-bearing invariant

**User only talks. Agent captures, proposes, writes.**

Any contribution that pushes users toward editing memory files manually — a script that surfaces patterns the user is then asked to review and edit, a UI that asks "review and approve this", a flow that says "open MEMORY.md and add" — will be rejected. The invariant is the value prop. Read `plugins/memory-kit/context/identity.md` and `docs/ARCHITECTURE.md` first.

## Pull requests

- Keep PRs focused. One feature or fix per PR.
- Match the existing style:
  - Pure Markdown for docs
  - Stdlib-only Python (no `pip install`)
  - Use English for code, commits, documentation, skills, prompt examples and additions to `AGENTS.md`.
    Journal entries may use any language.
- Validate and exercise before pushing:
  `claude plugin validate --strict ./plugins/memory-kit` and `python3 tools/check-repo.py`, then
  run the changed hook against a scratch repo for EVERY SessionStart `source` (startup · resume ·
  compact · fork · clear). A broken profile fails silently — that class of bug lived in the kit
  for a year. Run `claude plugin validate --strict .` for the marketplace too.
- A claim about Claude Code behaviour needs a probe, not a doc quote — put the probe, its result and the date in the
  PR description.
- If you change behavior, update `docs/CHANGELOG.md` (Added / Changed / Removed / Migration) and
  say so in the PR description. A layer change also touches `docs/ARCHITECTURE.md` and both readmes.
  Update or remove diagrams that no longer describe the behavior. Keep the release version in
  `VERSION`, `plugins/memory-kit/.claude-plugin/plugin.json` and the marketplace catalog in sync.

## Testing plugin changes

Run `python3 -B -m unittest discover -s plugins/memory-kit/hooks/tests`.
The suite runs the configured commands against disposable projects. For manual
inspection, use an empty scratch project. Confirm that a run without the marker
creates nothing. Enable the fixture with the marker, then test all six parts.

```bash
export CLAUDE_PROJECT_DIR="${CLAUDE_PROJECT_DIR:?Set the empty scratch project path}"
export CLAUDE_PLUGIN_ROOT="$PWD/plugins/memory-kit"
python3 "$CLAUDE_PLUGIN_ROOT/hooks/session-start.py" <<< '{"source":"startup"}'
mkdir -p "$CLAUDE_PROJECT_DIR/.claude/memory"
printf 'v1\n' > "$CLAUDE_PROJECT_DIR/.claude/memory-kit.enabled"
printf 'Fixture observation\n' > "$CLAUDE_PROJECT_DIR/.claude/memory/MEMORY.md"
for part in 1 2 3 4 5 6; do
  python3 "$CLAUDE_PLUGIN_ROOT/hooks/session-start.py" --part "$part" \
    <<< '{"source":"startup","session_id":"fixture"}'
done
```

Inspect the startup output and the six configured `--part N` responses. Each
`additionalContext` must stay within 10,000 characters. To verify delivery in Claude
Code, put a synthetic marker in the test cache and ask `claude -p` with tools disabled
to quote that line. Keep long instructions in on-demand skills and reference files.
Rules without a `paths:` filter load every session.

Exercise `guard-secrets.py` with a dummy key filename and an ordinary file under
the default, `all` and `off` modes of `CMK_SECRETS_GUARD`.

## Ground rules

- **Zero dependencies.** Hooks use Python stdlib and bash only. No `pip install`, no `npm install`, no external services.
- **Pure Markdown for content.** Keep the wiki and memory plain `.md` so any editor and any agent works. No tool-specific syntax the plain file would not survive.
- **Don't invent new layers.** The kit ships exactly: `MEMORY.md`, `context/handoffs/`, `.claude/rules/`, plugin skills, `knowledge/concepts/`, and optionally `projects/` in the user's repo. Proposals to add `playbooks/`, `wisdom/`, `lessons/`, `<role>-guidance/` need a high bar: we killed each at least once because real users never filled them, and the `daily/` chronicle went the same way.
- **Be kind in issues and PRs.** Assume good intent.

## What lives where (cheat sheet)

| If your contribution is... | It lives in... |
|---|---|
| New skill | `plugins/memory-kit/skills/<name>/SKILL.md` — namespaced `/memory-kit:<name>` automatically |
| Script fix | `plugins/memory-kit/hooks/lib/` — project paths from `CLAUDE_PROJECT_DIR`, never from `__file__` |
| New hook | `plugins/memory-kit/hooks/<name>.{py,sh}` + register in `plugins/memory-kit/hooks/hooks.json` (never in a user's `settings.json`) |
| Depth that shouldn't sit in context | `plugins/memory-kit/reference/<name>.md` |
| Doc fix | `README.md`, `template/AGENTS.md`, or `docs/*.md` |

## License

By contributing, you agree that your contributions will be licensed under the MIT License (see `LICENSE` in the project root).
