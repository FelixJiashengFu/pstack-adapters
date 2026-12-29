import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from build import ROOT, VERSION
from src.pack_files import EXECUTABLE
from src.platforms import HOSTS, ROLES
from src.portable import RECEIPT, STAGE, apply, load_bundle, manage

PACK = ROOT / "dist/universal"
MAIN = "pstack-poteto-mode"


class PortableTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.full = load_bundle(PACK)
        cls.small = {MAIN: {"SKILL.md": b"original\n"}, **{name: cls.full[name] for name in ROLES}}

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / "project 中文"
        self.root.mkdir()
        self.receipt = self.root / RECEIPT
        self.entry = self.root / ".agents/skills" / MAIN / "SKILL.md"

    def use(self, action, *keys, personal=False, units=None, **kwargs):
        with redirect_stdout(io.StringIO()):
            manage(action, self.root, personal, set(keys), units or self.small, **kwargs)

    def test_all_project_and_home_profiles(self):
        for personal in (False, True):
            targets = [k for k, h in HOSTS.items() if h.base(personal)]
            self.use("install", *targets, personal=personal, units=self.full)
            self.use("check", *targets, personal=personal, units=self.full)
            for key in targets:
                with self.subTest(key=key, personal=personal):
                    host = HOSTS[key]
                    folder = self.root / host.base(personal) / "skills"
                    self.assertEqual(len(list(folder.glob("pstack-*/SKILL.md"))), 60)
                    self.assertEqual(len(list((folder / MAIN / "playbooks").glob("*.md"))), 22)
                    self.assertIn(f"{host.project}/skills/", (folder / MAIN / "SKILL.md").read_text())
                    for file in EXECUTABLE:
                        if os.name != "nt":
                            self.assertTrue(os.access(folder / file, os.X_OK))
                    if not host.style:
                        continue
                    self.assertTrue(host.agents_doc.startswith("https://"))
                    for role in ROLES:
                        path = self.root / host.agent_path(personal, role)
                        data = path.read_text(encoding="utf-8")
                        if host.style == "codex":
                            if sys.version_info >= (3, 11):
                                import tomllib
                                record = tomllib.loads(data)
                            else:
                                record = {k: json.loads(v) for k, v in
                                          (line.split(" = ", 1) for line in data.splitlines())}
                            self.assertEqual(record["name"], role)
                            self.assertIn(f"[{role}]", record["developer_instructions"])
                        elif host.style == "kiro":
                            record = json.loads(data)
                            self.assertEqual(record["name"], role)
                            self.assertIn(f"[{role}]", record["prompt"])
                            self.assertIn(".kiro/skills/pstack-*/SKILL.md", record["resources"][0])
                        elif host.style == "iflow":
                            self.assertIn(f"agentType: {role}", data)
                            self.assertIn("whenToUse: " + json.dumps(ROLES[role]), data)
                            self.assertIn("proactive: false", data)
                            self.assertIn(f"[{role}]", data)
                        else:
                            _, header, body = data.split("---", 2)
                            field = "mode: subagent" if host.style == "subagent" else "name: " + role
                            self.assertIn(field, header)
                            self.assertEqual(json.loads(header.split("description: ")[1]), ROLES[role])
                            self.assertIn(f"[{role}]", body)
            self.use("uninstall", *targets, personal=personal, units=self.full)
            self.assertFalse(self.receipt.exists())
            self.assertFalse(any(p.is_file() for p in self.root.rglob("*")))

    def test_destination_contracts(self):
        for key, project, user in [
            ("codex", ".codex/agents", ".codex/agents"),
            ("kilo", ".kilo/agents", ".config/kilo/agents"),
            ("copilot", ".github/agents", ".copilot/agents"),
            ("droid", ".factory/droids", ".factory/droids"),
            ("devin", ".devin/agents", ".config/devin/agents"),
            ("qoder-cn", ".qoder/agents", ".qoder-cn/agents"),
            ("trae-cn", ".trae/agents", ".trae-cn/agents"),
            ("kimi", ".kimi-code/agents", ".kimi-code/agents"),
            ("codearts", ".codeartsdoer/agents", ".codeartsdoer/agents"),
        ]:
            for personal, expected in enumerate([project, user]):
                self.assertEqual(Path(HOSTS[key].agent_path(personal, "poteto-agent")).parent,
                                 Path(expected))
        self.assertEqual(HOSTS["copilot"].agent_path(False, "comment-sicko"),
                         ".github/agents/comment-sicko.agent.md")
        self.assertEqual(HOSTS["codex"].project, ".agents")
        with self.assertRaisesRegex(ValueError, "only supports"):
            self.use("install", "replit", personal=True)
        self.assertEqual(set(self.root.iterdir()), set())

    def test_install_from_release_archive(self):
        folder = self.root.parent / "unpacked"
        with ZipFile(PACK.parent / f"pstack-universal-{VERSION}.zip") as archive:
            archive.extractall(folder)
        def invoke(*args, success=True):
            r = subprocess.run([sys.executable, "-I", str(folder / "install.py"), *args],
                               cwd=self.root, capture_output=True, text=True, check=False,
                               env={**os.environ, "HOME": str(self.root), "USERPROFILE": str(self.root)})
            self.assertEqual(r.returncode == 0, success, r.stdout + r.stderr)
            return r.stdout
        self.assertIn("qoder-cn", invoke("list"))
        invoke("install", "unknown", "--user", success=False)
        invoke("install", "codex", success=False)
        invoke("install", "codex", "--project", str(folder), success=False)
        invoke("check", "--user", success=False)
        invoke("install", "codex", "--user", "--dry-run")
        self.assertFalse(any(self.root.iterdir()))
        invoke("install", "codex", "qwen-code", "--user")
        self.assertTrue(self.entry.is_file())
        self.assertTrue((self.root / ".qwen/agents/comment-sicko.md").is_file())
        invoke("check", "codex", "qwen", "--user")
        report = invoke("check", "--user")
        self.assertIn("codex, qwen", report)
        invoke("uninstall", "codex", "qwen", "--user")
        self.assertFalse(self.entry.exists())
        (folder / "skills" / MAIN / "worker.md").write_text("corrupt")
        invoke("install", "claude", "--project", ".", success=False)
        self.assertFalse((self.root / ".claude").exists())

    def test_download_metadata_is_not_installed_or_silently_deleted(self):
        folder = self.root.parent / "download"
        with ZipFile(PACK.parent / f"pstack-universal-{VERSION}.zip") as archive:
            archive.extractall(folder)
        (folder / "skills/.DS_Store").write_bytes(b"Finder")
        (folder / "skills" / MAIN / "Thumbs.db").write_bytes(b"Explorer")
        (folder / "skills" / MAIN / "._SKILL.md").write_bytes(b"\x00\x05\x16\x07resource fork")
        loaded = load_bundle(folder)
        self.assertEqual(loaded, self.full)
        self.use("install", "codex", units=loaded)
        stored = self.entry.parent / ".DS_Store"
        self.assertFalse(stored.exists())
        stored.write_bytes(b"user file")
        with self.assertRaisesRegex(ValueError, "local changes"):
            self.use("uninstall", "codex", units=loaded)
        self.assertEqual(stored.read_bytes(), b"user file")
        (folder / "skills" / MAIN / "._SKILL.md").write_bytes(b"ordinary file")
        with self.assertRaisesRegex(ValueError, "inventory"):
            load_bundle(folder)

    @unittest.skipIf(os.name == "nt", "Windows does not use Unix execute bits")
    def test_check_finds_all_broken_targets_and_install_repairs_executable(self):
        self.use("install", "codex", "qwen", "pi", units=self.full)
        tool = self.entry.parent / "scripts/worktree-audit.sh"
        tool.chmod(0o644)
        other = self.root / ".qwen/agents/poteto-agent.md"
        other.unlink()
        original = self.receipt.read_bytes()
        with self.assertRaises(ValueError) as error:
            self.use("check", units=self.full)
        self.assertIn("worktree-audit.sh", str(error.exception))
        self.assertIn(".qwen/agents/poteto-agent.md", str(error.exception))
        self.assertEqual(self.receipt.read_bytes(), original)
        self.assertFalse(os.access(tool, os.X_OK))
        self.use("install", "codex", "qwen", units=self.full, dry_run=True)
        self.assertFalse(os.access(tool, os.X_OK))
        self.use("install", "codex", "qwen", units=self.full)
        self.assertTrue(os.access(tool, os.X_OK))
        self.use("check", units=self.full)

    def test_check_scopes_and_shared_removal(self):
        with self.assertRaisesRegex(ValueError, "No .*targets"):
            self.use("check")
        self.use("install", "codex", "pi", "qwen")
        self.entry.write_text("user edit")
        self.use("check", "qwen")
        with self.assertRaisesRegex(ValueError, "local changes"):
            self.use("check")
        self.use("uninstall", "codex")
        self.assertEqual(self.entry.read_text(), "user edit")
        with self.assertRaisesRegex(ValueError, "local changes"):
            self.use("uninstall", "pi")

    def test_refcount_and_role_lifecycle(self):
        self.use("install", "codex", "pi", "trae", "qoder", "qoder-cn")
        self.use("install", "trae-cn")
        before = self.receipt.stat().st_mtime_ns
        self.use("install", "pi", "trae-cn")
        self.assertEqual(before, self.receipt.stat().st_mtime_ns)
        self.use("uninstall", "codex", "trae", "qoder-cn")
        self.use("check", "pi", "trae-cn", "qoder")
        self.assertTrue(self.entry.is_file())
        self.assertFalse((self.root / ".codex/agents/poteto-agent.toml").exists())
        self.assertTrue((self.root / ".trae/agents/poteto-agent.md").is_file())
        self.assertTrue((self.root / ".qoder/agents/comment-sicko.md").is_file())
        self.use("uninstall", "pi", "qoder", "trae-cn", dry_run=True)
        self.use("check", "pi")
        self.use("uninstall", "pi", "qoder", "trae-cn")
        self.use("uninstall", "pi")
        self.assertFalse(self.entry.exists())

    def test_conflicts_checked_before_writes(self):
        agent = self.root / ".qwen/agents/poteto-agent.md"
        agent.parent.mkdir(parents=True)
        agent.write_text("private")
        with self.assertRaisesRegex(ValueError, "Unmanaged"):
            self.use("install", "codex", "qwen")
        self.assertFalse(self.entry.exists())
        self.assertFalse(self.receipt.exists())
        self.use("install", "qwen", skills_only=True)
        self.use("check", "qwen")
        self.use("uninstall", "qwen")
        self.assertEqual(agent.read_text(), "private")

    def test_local_changes_missing_entries_repair_and_upgrade(self):
        self.use("install", "codex", skills_only=True)
        shutil.rmtree(self.entry.parent)
        with self.assertRaisesRegex(ValueError, "Missing"):
            self.use("check", "codex")
        self.use("install", "codex")
        self.assertTrue((self.root / ".codex/agents/poteto-agent.toml").exists())
        replacement = {**self.small, MAIN: {"SKILL.md": b"upgrade"}}
        self.use("install", "codex", units=replacement)
        self.assertEqual(self.entry.read_bytes(), b"upgrade")
        extra = self.entry.parent / "other"
        extra.mkdir()
        with self.assertRaisesRegex(ValueError, "local changes"):
            self.use("uninstall", "codex")
        extra.rmdir()
        self.entry.write_text("keep")
        for action in ("install", "uninstall", "check"):
            with self.assertRaisesRegex(ValueError, "local changes"):
                self.use(action, "codex")
        self.assertEqual(self.entry.read_text(), "keep")

    @unittest.skipIf(os.name == "nt", "symlink creation needs Windows developer mode")
    def test_links_and_receipt_cannot_redirect_operations(self):
        external = self.root.parent / "other"
        external.mkdir()
        link = self.root / ".agents"
        link.symlink_to(external)
        with self.assertRaisesRegex(ValueError, "Link"):
            self.use("install", "codex")
        self.assertFalse(any(external.iterdir()))
        link.unlink()
        self.use("install", "codex")
        self.entry.unlink()
        self.entry.symlink_to(external / "missing")
        with self.assertRaisesRegex(ValueError, "Link"):
            self.use("uninstall", "codex")
        self.assertTrue(self.entry.is_symlink())
        receipt = json.loads(self.receipt.read_text())
        receipt["hashes"]["../other"] = "0" * 64
        self.receipt.write_text(json.dumps(receipt))
        with self.assertRaisesRegex(ValueError, "Invalid"):
            self.use("uninstall", "codex")
        self.assertTrue(external.exists())

    def test_rollback_on_failed_commit_and_interrupted_operation(self):
        self.use("install", "codex")
        before = self.receipt.read_bytes()
        updated = {**self.small, MAIN: {"SKILL.md": b"changed"}}
        with (patch.object(Path, "replace", side_effect=OSError("storage failure")),
              self.assertRaisesRegex(OSError, "storage failure")):
            self.use("install", "codex", "claude-code", units=updated)
        self.assertEqual(before, self.receipt.read_bytes())
        self.assertEqual(self.entry.read_bytes(), b"original\n")
        self.assertFalse((self.root / ".claude/skills" / MAIN).exists())
        self.use("check", "codex")
        with self.assertRaisesRegex(ValueError, "Installation changed"):
            apply(self.root, {}, {}, None, b"stale")
        self.assertEqual(before, self.receipt.read_bytes())
        (self.root / STAGE).mkdir()
        with self.assertRaisesRegex(ValueError, "unfinished"):
            self.use("uninstall", "codex")
        self.assertTrue((self.root / STAGE).is_dir())
        self.assertTrue(self.entry.exists())
