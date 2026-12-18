#!/usr/bin/env python3

"""Check the kit repository or use --project PATH for an installed Markdown workspace."""

import argparse
from collections import Counter
from datetime import datetime
import os
import re
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--project", type=Path, help="check an installed project without the packaging checks")
project = parser.parse_args().project
ROOT = project.resolve() if project else Path(__file__).resolve().parent.parent
MEMORY = ROOT / ".memory"
validate_local = project is not None or os.path.lexists(MEMORY)
validate_agents = validate_local or os.path.lexists(ROOT / "AGENTS.md")
errors = []
checks = 0


def check(condition, message):
    global checks
    checks += 1
    if not condition:
        errors.append(message)


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


def compare(left, right, label):
    check(left == right, f"{label} differs")


def index_structure(value):
    result = []
    header_seen = False
    for line in value.splitlines():
        if line.startswith("|"):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if not header_seen:
                result.append("header: " + " | ".join(cells))
                header_seen = True
            elif all(cell and set(cell) <= {"-", ":"} for cell in cells):
                normalized = [re.sub(r"-+", "-", cell) for cell in cells]
                result.append("separator: " + " | ".join(normalized))
            continue
        result.append(line.rstrip())
    return "\n".join(result).strip()


required_memory = [
    ".memory/PROTOCOL.md",
    ".memory/README.md",
    ".memory/STATE.md",
    ".memory/PLAN.md",
    ".memory/adr/README.md",
    ".memory/notes/README.md",
    ".memory/evidence/README.md",
    ".memory/archive/README.md",
    *(f".memory/templates/{name}.md" for name in ("adr", "evidence", "note", "plan", "session", "stage-archive")),
]

if validate_agents:
    check((ROOT / "AGENTS.md").is_file(), "missing AGENTS.md")
if validate_local:
    for relative in required_memory:
        check((ROOT / relative).is_file(), f"missing {relative}")
if (ROOT / "AGENTS.md").is_file():
    check(".memory/PROTOCOL.md" in read("AGENTS.md"), "AGENTS.md must point to .memory/PROTOCOL.md")
if errors:
    for error in errors:
        print(f"FAIL: {error}")
    raise SystemExit(1)

markdown_files = list(MEMORY.rglob("*.md")) if validate_local else []
if not project:
    for relative in ("AGENTS.md", *required_memory):
        check((ROOT / "template" / relative).is_file(), f"missing template/{relative}")
    if errors:
        raise SystemExit("\n".join(errors))

    for base in (ROOT, ROOT / "template"):
        for name in ("CLAUDE.md", "GEMINI.md"):
            path = base / name
            label = path.relative_to(ROOT)
            check(not os.path.lexists(path), f"{label} should not exist")

    template_agents = read("template/AGENTS.md")
    marker = "\n## Project\n"
    check(marker in template_agents, "template/AGENTS.md missing ## Project section")
    if validate_agents:
        root_agents = read("AGENTS.md")
        check(marker in root_agents, "root AGENTS.md missing ## Project section")
        if marker in root_agents and marker in template_agents:
            compare(
                root_agents.split(marker, 1)[0],
                template_agents.split(marker, 1)[0],
                "AGENTS.md outside ## Project",
            )
        check("<...>" not in root_agents, "root AGENTS.md still contains placeholders")
        check(len(root_agents.splitlines()) <= 40, "root AGENTS.md exceeds 40 lines")
        markdown_files.append(ROOT / "AGENTS.md")

    if validate_local:
        shared = [
            ".memory/PROTOCOL.md",
            ".memory/notes/search-hidden-directories.md",
            ".memory/notes/migrating-existing-project.md",
        ]
        shared.extend(
            str(path.relative_to(ROOT))
            for path in sorted((MEMORY / "templates").glob("*.md"))
        )
        for relative in shared:
            template_path = ROOT / "template" / relative
            check(template_path.is_file(), f"missing template/{relative}")
            if template_path.is_file():
                compare(read(relative), template_path.read_text(encoding="utf-8"), relative)

        root_memory = read(".memory/README.md").split("\n## Template\n", 1)[0]
        root_memory = re.sub(r"\s+\(ADR-\d{4}\)", "", root_memory)
        compare(root_memory.strip(), read("template/.memory/README.md").strip(), "shared .memory/README.md")

        for relative in (
            ".memory/adr/README.md",
            ".memory/notes/README.md",
            ".memory/evidence/README.md",
            ".memory/archive/README.md",
        ):
            compare(
                index_structure(read(relative)),
                index_structure(read("template/" + relative)),
                relative + " structure",
            )

        for relative in (".memory/STATE.md", ".memory/PLAN.md"):
            value = read(relative)
            check("YYYY-MM-DD" not in value, f"{relative} still contains a date placeholder")
            check("<...>" not in value, f"{relative} still contains placeholders")

    for relative in ("template/AGENTS.md", "template/.memory/STATE.md"):
        limit = 40 if Path(relative).name == "AGENTS.md" else 80
        count = len(read(relative).splitlines())
        check(count <= limit, f"{relative} has {count} lines; limit is {limit}")


    check("<what this project is, one line>" in template_agents, "template project purpose placeholder is missing")
    check("**Updated:** YYYY-MM-DD" in read("template/.memory/STATE.md"), "template STATE.md date placeholder is missing")
    check("**Started:** YYYY-MM-DD" in read("template/.memory/PLAN.md"), "template PLAN.md date placeholder is missing")

    skill_root = ROOT / "skill/agent-memory-kit"
    skill_entry = skill_root / "SKILL.md"
    check(skill_entry.is_file(), "missing skill/agent-memory-kit/SKILL.md")

    template_root = ROOT / "template"
    bundled_template = skill_root / "assets/template"
    template_files = {path.relative_to(template_root) for path in template_root.rglob("*") if path.is_file()}
    bundled_files = {path.relative_to(bundled_template) for path in bundled_template.rglob("*") if path.is_file()}
    missing = sorted(str(path) for path in template_files - bundled_files)
    extra = sorted(str(path) for path in bundled_files - template_files)
    check(not missing and not extra, f"bundled starter has missing files {missing} and extra files {extra}")
    check(not any(path.is_symlink() for path in skill_root.rglob("*")), "skill package contains symbolic links")
    for path in sorted(template_files & bundled_files):
        compare((template_root / path).read_bytes(), (bundled_template / path).read_bytes(), f"bundled starter file {path}")

    if skill_entry.is_file():
        markdown_files.append(skill_entry)
    markdown_files.extend((ROOT / "template").rglob("*.md"))

link_pattern = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
for path in markdown_files:
    value = path.read_text(encoding="utf-8")
    for match in link_pattern.finditer(value):
        parts = match.group(1).split()
        if not parts:
            check(False, f"empty link in {path.relative_to(ROOT)}")
            continue
        target = parts[0].strip("<>")
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target = target.split("#", 1)[0]
        if not target or "<" in target:
            continue
        check((path.parent / target).resolve().exists(), f"broken link in {path.relative_to(ROOT)}: {target}")


def section(text, title):
    match = re.search(rf"^## {re.escape(title)}[ \t]*$([\s\S]*?)(?=^## |\Z)", text, re.M)
    return match[1].strip() if match else ""


def field(text, label):
    match = re.search(rf"^(?:- )?\*\*{re.escape(label)}:\*\*[ \t]*(.*)$", text, re.M)
    return match[1].strip() if match else ""


def content(path):
    # A template comment or placeholder cannot complete an action or an outcome.
    return re.sub(r"<!--.*?-->|<[^>\n]+>", "", path.read_text(encoding="utf-8"), flags=re.S)


def check_journals(state):
    last = field(state, "Last session").strip("`")
    pending, closed = {}, {}
    for path in sorted((MEMORY / "journal").glob("????-??-??-*.md")):
        name = f"journal/{path.name}"
        text = content(path)
        resume = section(text, "Resume Point")
        outcome = section(text, "Outcome")
        phase = field(resume, "Phase")
        if re.search(r"^(?:- )?\*\*Phase:\*\*", resume, re.M):
            check(bool(phase) and len(re.findall(r"^(?:- )?\*\*Phase:\*\*", resume, re.M)) == 1,
                  f"{name}: ambiguous checkpoint phase")
        if not phase:
            # Older journals used Outcome alone and could retain a stale checkpoint.
            if outcome:
                closed[name] = None
            elif resume and resume != "Session finished, see Outcome.":
                pending[name] = "legacy"
            else:
                check(False, f"{name}: missing checkpoint and Outcome")
            continue
        if phase in ("active", "closing"):
            pending[name] = phase
            check(bool(field(resume, "Next action")), f"{name}: missing Next action")
        elif phase == "closed":
            check(bool(outcome), f"{name}: missing Outcome")
            check("Session finished, see Outcome." in resume, f"{name}: unfinished Resume Point")
            try:
                closed[name] = datetime.strptime(field(resume, "Closed"), "%Y-%m-%dT%H:%M:%SZ")
            except ValueError:
                check(False, f"{name}: missing or invalid UTC close time")
        else:
            check(False, f"{name}: unknown phase {phase}")

    for name, phase in pending.items():
        print(f"Review {phase} session: {name}")
    check(len(pending) <= 1, "multiple unfinished sessions: " + ", ".join(pending))
    # A closing writer can crash before OR after STATE was replaced.
    if pending.get(last) == "closing":
        return
    if not closed:
        check(last == "_none yet_", "STATE.md: expected Last session _none yet_")
        return
    check(last in closed, f"STATE.md: Last session {last!r} is not a completed journal")
    stamped = {name: stamp for name, stamp in closed.items() if stamp}
    if stamped:
        newest = max(stamped, key=stamped.get)
        check(stamped.get(last) == stamped[newest], f"STATE.md: stale Last session, check {newest}")


def local_links(path, text):
    return {(path.parent / target.split("#")[0]).resolve() for target in link_pattern.findall(text)
            if target and not target.startswith(("#", "http:", "https:", "mailto:"))}


def indexed_files(folder):
    index = MEMORY / folder / "README.md"
    for row in content(index).splitlines():
        row = row.lstrip()
        if row.startswith("|"):
            # Count archive entries by the Stage cell, ignoring citations in the outcome.
            entry = row.split("|", 2)[1] if folder == "archive" else row
            yield from local_links(index, entry)


def task_rows(plan):
    """Keep indented proof links and reasons with their nearest enclosing task."""
    rows = []
    parents = []
    for line in section(plan, "Tasks").expandtabs(4).splitlines():
        body = line.lstrip(" ")
        indent = len(line) - len(body)
        while parents and indent <= parents[-1][0]:
            parents.pop()
        match = re.fullmatch(r"[-+*] +\[(.)\] +(.*)", body)
        if match:
            lines = [match[2]]
            rows.append((match[1], lines))
            parents.append((indent, lines))
        elif parents:
            parents[-1][1].append(line)
    return [(status, "\n".join(lines)) for status, lines in rows]


def check_plans(state):
    proofs = {}
    for path in indexed_files("evidence"):
        if path.parent != MEMORY / "evidence" or not path.is_file() or path.name == "README.md":
            continue
        text = content(path)
        if re.match(r"Done\b", section(text, "Verdict")):
            proofs[path] = {key.strip() for key in field(text, "Tasks").split(",")}

    archives = Counter(indexed_files("archive"))
    stages = set()
    for path in [MEMORY / "PLAN.md", *sorted((MEMORY / "archive").glob("????-??-??-*.md"))]:
        plan = content(path)
        header = re.search(r"^# Plan: Stage (\d+)\b", plan, re.M)
        if not header:
            check(False, f"{path.name}: missing stage number")
            continue
        stage = header[1]
        check(stage not in stages, f"{path.name}: duplicate stage {stage}")
        stages.add(stage)
        archived = path.parent == MEMORY / "archive"
        if archived:
            check(path.name.endswith(f"-stage-{stage}.md"), f"{path.name}: archive name and stage disagree")
            check(archives[path] > 0, f"{path.name}: missing archive index row")
            check(archives[path] <= 1, f"{path.name}: duplicate archive index row for stage {stage}")
        else:
            check(field(state, "Stage").split()[:1] == [stage], "STATE.md and PLAN.md disagree on stage")
        tasks = task_rows(plan)
        check(bool(tasks), f"{path.name}: no tasks")
        ids = set()
        for status, task in tasks:
            key = task.split(maxsplit=1)[0] if task.strip() else ""
            check(re.fullmatch(rf"S{stage}-[0-9]+", key), f"{path.name}: missing or invalid task ID in {task}")
            check(key not in ids, f"{path.name}: duplicate task {key}")
            ids.add(key)
            check(status in ("x-" if archived else " ~x!-"), f"{path.name}: invalid status [{status}] for {key}")
            if status in "-!":
                check(re.search(r"Reason: \S", task), f"{path.name}: {key} needs a reason")
            if status == "x":
                links = local_links(path, task)
                check(any(key in proofs.get(link, set()) for link in links),
                      f"{path.name}: {key} needs indexed evidence with matching Tasks and Done verdict: {task}")

        if archived:
            closure = field(section(plan, "Stage results"), "Evidence")
            links = local_links(path, closure)
            covered = {key for link in links for key in proofs.get(link, ()) if key}
            check(bool(covered), f"{path.name}: missing stage closure evidence for stage {stage}")
            unknown = covered - ids
            check(not unknown, f"{path.name}: stage closure evidence names unknown tasks: {', '.join(sorted(unknown))}")


if validate_local:
    state = content(MEMORY / "STATE.md")
    check(len(state.splitlines()) <= 80, "STATE.md exceeds 80 lines")
    check_journals(state)
    check_plans(state)

if errors:
    for error in errors:
        print(f"FAIL: {error}")
    print(f"Validation failed: {len(errors)} error(s) across {checks} checks.")
    raise SystemExit(1)

print(f"OK: {checks} checks passed.")
