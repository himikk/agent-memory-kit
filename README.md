# Agent Memory Kit

Agent Memory Kit provides **harness-independent project memory for AI coding
agents**. Plans, decisions, checkpoints, and verification records live in Markdown
inside the project, so work can resume in a new session or with a different agent
tool that follows the same protocol.

Use one memory writer per working tree. This repository maintains two independent
distributions. They use different state files and never synchronize automatically.

| Distribution | Entry point | Where work resumes |
|---|---|---|
| [Portable skill](skill/agent-memory-kit/SKILL.md) | `AGENTS.md` | `.memory/` journal, plan and snapshot |
| [Optional Claude Code plugin](plugins/memory-kit/README.md) | `/memory-kit:setup` | Project cache and published handoff |

## Portable skill

Copy the entire [skill directory](skill/agent-memory-kit/) into your agent's skill
directory, including its hidden files. Ask the agent to set up project memory.
For a new project it installs the [clean starter](template/) and fills the project
section of `AGENTS.md`, the sole instruction file. For an existing project it
[merges instructions](template/.memory/notes/migrating-existing-project.md)
without replacing host files. The starter needs only Markdown.

Setups in Git repositories add `/.memory/` and `/AGENTS.md` to the root
`.gitignore` by default. Users can choose to share either through Git.

[The protocol](template/.memory/PROTOCOL.md) separates read-only inspection from
writing sessions. Before work, check for unfinished sessions. Keep a checkpoint
through closing and link checked tasks to indexed evidence. Skills, prompts,
documentation and additions to `AGENTS.md` use English. Journal entries may use
any language.

This checkout keeps root `.memory/` and `AGENTS.md` local. On a fresh checkout,
use the portable skill to initialize them from `template/`. Fill the project
section of `AGENTS.md` and set the plan and state for this checkout. For plugin
work, follow the [contribution guide](docs/CONTRIBUTING.md).

Run `python3 tools/check_memory.py` to check the packaged starter and any local
memory present. Use `python3 tools/check_memory.py --project /path/to/project` to
validate an existing installation.

## Claude Code plugin

The following sections cover the optional plugin. Its hooks read the cache and
handoff on startup. The user approves promotions to rules or knowledge articles.
The plugin has no database or separate service.

[![Version](https://img.shields.io/github/v/release/awrshift/agent-memory-kit?label=version&color=CFEF4A&cacheSeconds=1800)](https://github.com/awrshift/agent-memory-kit/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-55503E?labelColor=55503E&color=55503E)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-CFEF4A)](#install)

## How it works

1. During authorized work, the agent keeps a short checkpoint and records dated
   observations by scope. Project tasks live in the project's own backlog.
2. Run `/memory-kit:close-session` or ask to wrap up. The agent reviews actual
   observation dates, writes approved promotions and verifies a unique handoff.
3. The agent publishes the handoff path in the cache. If closing was interrupted,
   reconcile the checkpoint and working tree before continuing.

## Install

Inside the folder you work in, in Claude Code:

```shell
/plugin marketplace add awrshift/agent-memory-kit
/plugin install memory-kit@memory-kit
/memory-kit:setup
```

Setup shows the proposed changes before writing. Run `/memory-kit:setup` once
per working copy when upgrading from a version without the local activation
marker. It preserves existing notes. Removing `.claude/memory-kit.enabled` disables
memory hooks without deleting data. The separate secrets guard remains installed.

Git is optional. To update the plugin, run `claude plugin marketplace update
memory-kit`, then `claude plugin update memory-kit@memory-kit` and restart the
session. Setup also asks which system owns memory if native auto memory is active.

## Many clients, one agent

Use one `projects/<name>/` folder for each client's map, backlog and documents.
Cache entries carry a project key or an explicit `shared` scope. The hook loads
repository-wide context. Use separate repositories when clients require isolation.

## What is inside the plugin

A plugin install hides its file tree, so here is all of it.

### Hooks — run by themselves

Wired in `hooks/hooks.json`; nothing to add to your settings.

| Hook | When | What it does | Off-switch / knob |
|---|---|---|---|
| `session-start.py` | every session start (startup · clear · resume · compact · fork) | Loads the working agreement (`context/identity.md`), the nudges that fire (memory over its caps, blocks in memory headed by a session or a date, a path in memory that no longer exists), session stats, your `MEMORY.md`, the published handoff and `knowledge/index.md` or its path. After a compaction it gives back what compaction dropped; on `resume` only the nudges and stats. It runs as six parts (`--part 1` … `--part 6`), each under Claude Code's 10,000-character cap on one hook's context — over that cap the model would see only a short preview | `CMK_INJECT_BUDGET` (48000) · `CMK_MEMORY_LINE_CAP` (180) · `CMK_MEMORY_BYTE_CAP` (32768) · `CMK_MEMORY_MAXLINE_CAP` (3000) |
| `pre-compact.sh` | before the conversation is compacted | A manual `/compact` waits until memory was saved in the last 2 minutes and sits inside its caps. An automatic compaction is never blocked (that would fail your request); if it ran over unsaved memory, the next context opens with "save memory now" | Same three cache limits as startup |
| `guard-secrets.py` | before a read, an edit, a write or a shell command | Keeps private keys and certificates (`*.pem`, `id_rsa*`, `*.p12`) out of the transcript, whether by a file tool, a shell command or a redirection. With `CMK_SECRETS_GUARD=all` it guards env files too (`.env`, `.env.local`, …; `.env.example` is never secret) | `CMK_SECRETS_GUARD=all` · `CMK_SECRETS_GUARD=off` |
| `session-end.sh` | when the session ends | Appends one timestamp line to `.claude/memory-kit-state/session-end.log`, nothing else | none |

The secrets guard blocks the action if it crashes or times out, instead of letting it through (Claude Code 2.1.295 or
later). Shared code in `hooks/lib/`: `cmdparse.py` (the shell-command parser the secrets guard reads commands with),
`memory_limits.py` (shared size limits), `stale-refs.py` (finds paths in memory that no longer exist), `statefs.py` and `state.sh` (write the kit's state files
safely: never through a symlink, never outside the project). Every limit in detail:
[`plugins/memory-kit/README.md`](plugins/memory-kit/README.md).

### Skills — you call them, or just say what you want

All are named `/memory-kit:<name>`. Until a skill runs, only its one-line description sits in the context.

| Skill | What it does |
|---|---|
| `close-session` | The end-of-day ritual: capture what is new, look for patterns on 3+ dates, promote on your yes, verify the handoff, publish the header. Also triggers from plain words ("we're done for today"). |
| `memory-audit` | When memory trips a cap: a table of moves (to the knowledge base, to a rule, or out) for your approval, then the moves. Also triggers from plain words ("audit memory"). |
| `setup` | Adopts the kit in this folder and settles how it coexists with Claude Code's own auto memory. You start it by typing `/memory-kit:setup`. |
| `tour` | A walkthrough of the kit on your own files. You start it by typing `/memory-kit:tour`. |

`setup` and `tour` are user-invoked only (`disable-model-invocation: true`): their descriptions stay out of the
context, and the agent never starts them on its own.

### Reference — depth, read only when needed

`reference/` costs nothing until opened.

| Doc | Read it when |
|---|---|
| `reference/adoption.md` | After an install or an upgrade: which of the kit's habits to take as is, adapt or skip in this folder |
| `reference/doc-governance.md` | Keeping documents true: one home per fact, dated status, safe retention of dated records |
| `reference/decisions-log.md` | Recording a decision in a lean numbered ledger, one per project |

### Templates and the working agreement

Copied by `setup` or a skill when needed; none loads by itself.

- **Memory files:** `templates/MEMORY-TEMPLATE.md`, `templates/HANDOFF-TEMPLATE.md`,
  `templates/workspace/knowledge-index.md`.
- **Rules:** `templates/rule-template.md` — the shape of a good rule: one checkable always/never, scoped by `paths:`
  so it loads only where it applies.
- **Per project:** `templates/workspace/project/README-TEMPLATE.md` (the project's map) and `BACKLOG-TEMPLATE.md`.
- **First day:** `templates/workspace/ONBOARDING-BACKLOG.md` — a first day in five tasks.
- **The working agreement:** `context/identity.md`, injected at startup, clear, fork and after compaction.

```
plugins/memory-kit/
├── hooks/        hooks.json · session-start.py · pre-compact.sh · guard-secrets.py · session-end.sh · lib/ · tests/
├── skills/       close-session · memory-audit · setup · tour
├── reference/    adoption.md · doc-governance.md · decisions-log.md
├── templates/    memory · rule · workspace · project
└── context/      identity.md
```

## What it creates in your folder

Only state, and only after `setup`:

```
your-folder/
├── .claude/memory/MEMORY.md     hot cache: dated one-liners, capped at 180 lines / 32 KiB / 3000 chars a line
├── .claude/memory-kit.enabled   local activation marker
├── .claude/memory-kit-state/    session counter and hook logs
├── context/handoffs/            one note per session; published path in the cache header
├── knowledge/                   index.md + concepts/: one article per settled topic, written after your yes
├── .claude/rules/               always / never, only what you promoted
└── projects/<client>/           each client's own documents: README (the map), BACKLOG, and what the work adds
```

A candidate needs three distinct observation dates for the same fact and scope.
Verify the approved destination and index before removing the source entry.

`setup` writes `.claude/settings.json` only after you approve the diff it shows (`"autoMemoryEnabled": false` if the
kit owns memory).

## Privacy and cost

- **The kit itself sends nothing.** No hook opens a network connection; all are readable Python or shell, standard
  library only. Claude Code sends what it reads, memory included, to the model, as with any file in the conversation.
- Setup proposes Git exclusions for the personal cache, handoffs, deferred
  audits, activation marker and runtime files. Check already tracked files
  separately. Ignored notes may have no backup.
- SessionEnd logs a timestamp. An interrupted close keeps its checkpoint and
  the last published handoff available for recovery.
- **Cost at session start:** about 6.5–8.5k tokens on three working repositories (measured 2026-09-26), bounded by the
  memory caps, plus the skill descriptions. Skill bodies, `reference/` and templates cost nothing until used.

## Origin

The Claude Code plugin was built and used daily by one operator since March 2026, across marketing, research and product work. Layers that
quietly rotted were retired — a daily journal, a rolling status file, a staging layer
([Architecture](docs/ARCHITECTURE.md), «What's NOT in the architecture»).

**Tell me how your first week went:** [open a note](https://github.com/awrshift/agent-memory-kit/issues/new?template=first-week.md).

[Architecture](docs/ARCHITECTURE.md) · [Changelog](docs/CHANGELOG.md) · [Contributing](docs/CONTRIBUTING.md) ·
[Privacy](PRIVACY.md) · [Security](SECURITY.md) ·
[Issues](https://github.com/awrshift/agent-memory-kit/issues) · MIT, see [LICENSE](LICENSE).
