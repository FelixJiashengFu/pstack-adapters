import hashlib
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from build import COMMIT, ROOT, VERSION
from src.render import ROLES

DIST = ROOT / "dist"
PACKS = [DIST / name for name in ("antigravity", "dsh", "universal")]


class PackageTests(unittest.TestCase):
    def test_same_inventory_and_valid_names(self):
        for root in PACKS:
            entries = list((root / "skills").glob("*/SKILL.md"))
            self.assertEqual(len(entries), 60)
            self.assertEqual(len(list((root / "skills/pstack-poteto-mode/playbooks").glob("*.md"))), 22)
            for file in entries:
                _, header, body = file.read_text().split("---", 2)
                name = file.parent.name
                self.assertRegex(name, r"^pstack-[a-z0-9-]{1,57}$")
                self.assertIn("name: " + name + "\n", header)
                self.assertTrue(json.loads(header.split("description: ")[1]))
                self.assertTrue(body.strip())
                self.assertIn(f"skills/{name}/SKILL.md", (root / "CATALOG.md").read_text())
        names = {x.name for x in (PACKS[0] / "skills").iterdir()}
        for root in PACKS[1:]:
            self.assertEqual(names, {x.name for x in (root / "skills").iterdir()})

    def test_references_and_host_names(self):
        for root in PACKS:
            for file in (root / "skills").rglob("*.md"):
                if "scripts" in file.relative_to(root).parts:
                    continue
                text = file.read_text()
                self.assertNotRegex(text, r"\.cursor/|claude-opus-|gemini-4-neon|subagent_type:|cursor-team-kit|agent-transcripts/")
                for ref in re.findall(r"\]\(([^) ]+)\)", text):
                    if ":" not in ref and not ref.startswith("#"):
                        self.assertTrue((file.parent / ref.split("#")[0]).exists(), (file, ref))
            mode = (root / "skills/pstack-poteto-mode/SKILL.md").read_text()
            dispatch = {"antigravity": "invoke_subagent", "dsh": "pstack_delegate",
                        "universal": "Check the current host's agent list"}
            self.assertIn(dispatch[root.name], mode)
            self.assertNotIn("Cursor's a bounded", mode)
            for role in ROLES:
                brief = root / "skills/pstack-poteto-mode/references/roles" / (role + ".md")
                self.assertEqual(brief.read_bytes(), (ROOT / "src/agents" / brief.name).read_bytes())
            self.assertTrue((root / "skills/pstack-poteto-mode/worker.md").is_file())

    def test_agents(self):
        for root in PACKS:
            self.assertEqual({f.stem for f in (root / "agents").glob("*.md")}, set(ROLES))
            self.assertIn("scientific", (root / "skills/pstack-no-comments/SKILL.md").read_text())
            self.assertIn("calibration", (root / "agents/comment-sicko.md").read_text())
            self.assertIn("worker.md", (root / "agents/poteto-agent.md").read_text())
        for role in ROLES:
            data = (PACKS[0] / "agents" / f"{role}.md").read_text()
            for field in ["mainAgent: true", "subagent: true", "model: inherit", "name: " + role]:
                self.assertIn(field, data.split("---")[1])
        manifest = json.loads((PACKS[0] / "plugin.json").read_text())
        self.assertEqual(manifest["version"], VERSION)
        self.assertTrue((PACKS[0] / manifest["logo"]).exists())
        self.assertEqual(json.loads((PACKS[1] / "package.json").read_text())["version"], VERSION)

    def test_archives(self):
        checks = (DIST / "SHA256SUMS").read_text()
        for root in PACKS:
            path = DIST / f"pstack-{root.name}-{VERSION}.zip"
            self.assertIn(hashlib.sha256(path.read_bytes()).hexdigest() + "  " + path.name, checks)
            with ZipFile(path) as z:
                self.assertEqual(json.loads(z.read("upstream.json"))["commit"], COMMIT)
                self.assertIn(b"Lauren Tan", z.read("LICENSE.pstack"))
                files = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
                self.assertEqual(files, set(z.namelist()))
                for rel in files:
                    self.assertEqual(z.read(rel), (root / rel).read_bytes())
                    self.assertNotIn(b"/Users/", z.read(rel), rel)
                self.assertTrue(z.getinfo("skills/pstack-poteto-mode/scripts/worktree-audit.sh").external_attr >> 16 & 0o111)

    def test_audit_worktrees_with_spaces(self):
        script = PACKS[0] / "skills/pstack-poteto-mode/scripts/worktree-audit.sh"
        with tempfile.TemporaryDirectory() as home:
            repo = Path(home) / "project name"
            repo.mkdir()
            env = {"HOME": home, "PATH": os.environ["PATH"], "GIT_CONFIG_NOSYSTEM": "1"}
            def git(*args):
                subprocess.run(["git", *args], env=env, cwd=repo, check=True, capture_output=True)
            git("init", "-q", "-b", "main")
            git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                "commit", "--allow-empty", "-m", "fixture")
            git("worktree", "add", "-b", "other", "../other tree")
            marker = repo.parent / "other tree/keep.txt"
            marker.write_text("untouched")
            out = subprocess.check_output(["bash", script, "-b", "main", repo], env=env, text=True)
            self.assertIn("yes\tinspect\t", out)
            self.assertIn("yes\tclean\t", out)
            self.assertEqual(marker.read_text(), "untouched")
