"""Integration checks using real hook commands and disposable project directories."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

PLUGIN = Path(__file__).resolve().parents[2]
HOOKS = json.loads((PLUGIN / "hooks/hooks.json").read_text())["hooks"]


class MemoryContract(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("CMK_", "CLAUDE_"))}
        self.env.update(CLAUDE_PLUGIN_ROOT=str(PLUGIN), CLAUDE_PROJECT_DIR=tmp.name,
                        GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

    def put(self, rel, text=""):
        file = self.root / rel
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")
        return file

    def enable(self):
        self.put(".claude/memory-kit.enabled", "v1\n")

    def run_hook(self, event, **payload):
        payload["session_id"] = "run-1"
        chunks = []
        for hook in HOOKS[event][0]["hooks"]:
            result = subprocess.run(hook["command"], shell=True, cwd=self.root, env=self.env,
                                    capture_output=True, text=True, input=json.dumps(payload), timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            if result.stdout:
                data = json.loads(result.stdout)
                if event == "PreCompact":
                    return data
                text = data["hookSpecificOutput"]["additionalContext"]
                self.assertLessEqual(len(text.encode("utf-16-le")) // 2, 10_000)
                chunks.append(text)
        return "".join(chunks)

    def test_unrelated_memory_does_not_opt_in_any_state_hook(self):
        self.put("context/handoffs/work-2026-01-01.md", "foreign note")
        self.put(".claude/memory/MEMORY.md", "private fixture")
        for marker in ["absent", "symlink"]:
            if marker == "symlink":
                (self.root / ".claude/memory-kit.enabled").symlink_to("memory/MEMORY.md")
            before = set(self.root.rglob("*"))
            startup = self.run_hook("SessionStart", source="startup")
            self.assertNotIn("private fixture", startup)
            self.assertNotIn("foreign note", startup)
            self.assertEqual(self.run_hook("PreCompact", trigger="manual"), {})
            self.run_hook("SessionEnd")
            self.assertEqual(before, set(self.root.rglob("*")))

    def test_unrelated_handoffs_alone_never_block_manual_compaction(self):
        self.put("context/handoffs/misc.md")
        self.assertEqual(self.run_hook("PreCompact", trigger="manual"), {})
        self.run_hook("SessionEnd")
        self.assertFalse((self.root / ".claude").exists())

    def test_old_foreign_files_survive_adopted_startup(self):
        self.enable()
        self.put(".claude/memory/MEMORY.md", "cache")
        files = [self.put(".claude/" + d + "/notes.md") for d in ("state", "memory-kit-state")]
        for f in files:
            os.utime(f, (1, 1))
        self.run_hook("SessionStart", source="startup")
        self.assertTrue(all(f.exists() for f in files))
        self.assertTrue((self.root / ".claude/memory-kit-state/session_count").exists())

    def test_linked_inputs_are_not_injected_or_counted_as_a_saved_cache(self):
        self.enable()
        with tempfile.TemporaryDirectory() as external:
            target = Path(external)
            for name in ("MEMORY.md", "index.md", "handoffs/other-2026-02-01.md"):
                path = target / name
                path.parent.mkdir(exist_ok=True)
                path.write_text("external-private-data")
            for name in (".claude/memory", "context", "knowledge"):
                (self.root / name).symlink_to(target, target_is_directory=True)
            printed = self.run_hook("SessionStart", source="startup")
            self.assertNotIn("external-private-data", printed)
            self.assertEqual(self.run_hook("PreCompact", trigger="manual").get("decision"), "block")

    def test_default_limits_accept_exact_boundary_and_reject_extra_crlf_byte(self):
        self.enable()
        self.env.update(CMK_MEMORY_LINE_CAP="invalid", CMK_MEMORY_MAXLINE_CAP="0",
                        CMK_MEMORY_BYTE_CAP="6")
        for content, over in (("é\r\nxx", False), ("é\r\nxxx", True)):
            self.put(".claude/memory/MEMORY.md", content)
            printed = self.run_hook("SessionStart", source="startup")
            self.assertEqual("MEMORY DISCIPLINE TRIGGER" in printed, over)
            self.assertEqual(self.run_hook("PreCompact", trigger="manual").get("decision") == "block", over)

    def test_default_ignore_rules_protect_local_files(self):
        setup = (PLUGIN / "skills/setup/SKILL.md").read_text()
        self.put(".gitignore", setup.split("```gitignore\n")[1].split("```")[0])
        subprocess.run(["git", "init", "-q"], env=self.env, cwd=self.root, check=True)
        for path, code in {".claude/memory-kit.enabled": 0, ".claude/memory/MEMORY.md": 0,
                           "context/handoffs/task-2026-02-01.md": 0,
                           "context/handoffs/HANDOFF-TEMPLATE.md": 1, "context/audits/memory-audit-deferred-2026-01-02.md": 0,
                           ".claude/memory-kit-state/hook.log": 0, ".claude/state/foreign.md": 1}.items():
            with self.subTest(path=path):
                res = subprocess.run(["git", "check-ignore", "-q", "--", path], env=self.env, cwd=self.root)
                self.assertEqual(res.returncode, code)

    def test_latest_close_beats_touched_legacy_file_and_same_day_session(self):
        self.enable()
        self.put(".claude/memory/MEMORY.md", "cache")
        files = ["a-2026-12-01T120000Z-id2", "z-2026-12-01T110000Z-id1", "x-2026-10-10", "README"]
        for i, slug in enumerate(files):
            f = self.put("context/handoffs/" + slug + ".md", "SESSION-" + str(i))
            os.utime(f, (100+i, 100+i))
        printed = self.run_hook("SessionStart", source="startup")
        self.assertIn("SESSION-0", printed)
        self.assertNotIn("SESSION-3", printed)

    def test_legacy_handoffs_follow_embedded_date(self):
        self.enable()
        earlier = self.put("context/handoffs/old-2026-01-01.md", "old instruction")
        self.put("context/handoffs/new-2026-02-01.md", "recent instruction")
        os.utime(earlier, (2000000000, 2000000000))
        self.assertIn("recent instruction", self.run_hook("SessionStart", source="startup"))

    def test_interrupted_close_preserves_last_confirmed_handoff(self):
        self.enable()
        confirmed = "context/handoffs/app-2026-01-01T090000Z-id.md"
        self.put(confirmed, "CONFIRMED-WORK")
        self.put("context/handoffs/other-2026-02-01T090000Z-id.md", "UNVERIFIED-DRAFT")
        self.put(".claude/memory/MEMORY.md",
                 f"**Last handoff:** `{confirmed}`\n**Checkpoint:** closing app-2\n")
        printed = self.run_hook("SessionStart", source="startup")
        self.assertIn("CONFIRMED-WORK", printed)
        self.assertNotIn("UNVERIFIED-DRAFT", printed)
        self.assertIn("Reconcile", printed)

    def test_configured_hooks_deliver_six_topics_and_opening(self):
        self.enable()
        rows = ["[2026-12-18] State heading", "---"]
        for i in range(1, 7):
            rows.append(f"## Topic {i}")
            rows.extend(f"[2026-12-18] item-{i:02}-{j:02} " + "x"*185 for j in range(25))
        self.put(".claude/memory/MEMORY.md", "\n".join(rows) + "\n")
        self.put("context/handoffs/task-2026-12-18.md", "## Opening\nHANDOFF-ACTION")
        self.put("knowledge/index.md", "INDEX-ENTRY")
        text = self.run_hook("SessionStart", source="startup")
        self.assertEqual(text.count("item-"), 150)
        self.assertIn("HANDOFF-ACTION", text)
        self.assertIn("INDEX-ENTRY", text)
        self.assertNotIn("context exceeds", text)

    def test_tight_budget_reserves_opening_and_index_path(self):
        self.enable()
        self.env["CMK_INJECT_BUDGET"] = "8000"
        self.put(".claude/memory/MEMORY.md", ("a" * 1000 + "\n") * 20)
        self.put("context/handoffs/task-2026-12-18.md", "x\n" * 2900 + "## Opening\nNEXT-ACTION")
        self.put("knowledge/index.md", "z" * 2000)
        printed = self.run_hook("SessionStart", source="startup")
        self.assertIn("NEXT-ACTION", printed)
        self.assertIn("knowledge/index.md", printed)
        self.assertLessEqual(len(printed), 8250)

    def test_memory_limits_agree_with_manual_compaction(self):
        self.enable()
        for data, overrides in [("a\n"*180 + "a", {}), ("a\nb\nc\n", {"CMK_MEMORY_LINE_CAP": "2"}),
                                ("ééé", {"CMK_MEMORY_BYTE_CAP": "5"}), ("abc", {"CMK_MEMORY_MAXLINE_CAP": "2"})]:
            with self.subTest(overrides=overrides):
                self.put(".claude/memory/MEMORY.md", data)
                self.env.update(overrides)
                self.assertIn("MEMORY DISCIPLINE TRIGGER", self.run_hook("SessionStart", source="startup"))
                self.assertEqual(self.run_hook("PreCompact", trigger="manual").get("decision"), "block")
                for name in overrides:
                    self.env.pop(name)
