import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from build import ROOT
from src.portable import fingerprint, inspect

SKILLS = ROOT / "dist/universal/skills"
WATCH = SKILLS / "pstack-poteto-mode/scripts/watch-pr"


class RuntimeTests(unittest.TestCase):
    def test_packs_ship_only_runtime_files(self):
        for host in ("dsh", "universal", "antigravity"):
            root = ROOT / "dist" / host / "skills"
            self.assertFalse((root / "pstack-statechart/scripts/test").exists())
            self.assertFalse((root / "pstack-poteto-mode/scripts/bootstrap.ts").exists())
            self.assertFalse(list(root.rglob("*.test.ts")))
            self.assertTrue((root / "pstack-statechart/scripts/lean/Extract.lean").is_file())
            self.assertTrue((root / "pstack-statechart/scripts/backends/mermaid.ts").is_file())

    def test_watcher_works_offline_without_modifying_the_install(self):
        before = fingerprint(inspect(WATCH.parent))
        with tempfile.TemporaryDirectory() as home:
            env = {"HOME": home, "PATH": os.environ["PATH"]}
            run = subprocess.run([WATCH / "watch-pr", "--help"], check=False, env=env, cwd=home,
                                 capture_output=True, text=True, timeout=10)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("--queued-stack", run.stdout)
            self.assertIn("--status-only", run.stdout)
            self.assertEqual(before, fingerprint(inspect(WATCH.parent)))

    def test_statechart_entry_point_loads_without_test_corpus(self):
        entry = SKILLS / "pstack-statechart/scripts/statechart"
        with tempfile.TemporaryDirectory() as tmp:
            run = subprocess.run([entry, "example.tla"], check=False, cwd=tmp, capture_output=True,
                                 text=True, timeout=10)
            self.assertEqual(run.returncode, 2, run.stderr)
            self.assertIn("Cannot find the TLC config example.cfg", run.stderr)
            self.assertFalse(list(Path(tmp).iterdir()))
