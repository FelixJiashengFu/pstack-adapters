import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import install as installer

SCRIPT = Path(__file__).resolve().parents[1] / "src" / "install.py"


class InstallerTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve() / "DSH home"
        self.bundle = self.home.parent / "package"
        self.target = self.home / "pstack-adapters"
        self.link = self.home / "skills" / "pstack-b"
        for file in ("dsh.mjs", "cordis.patch.yml", "agents/poteto-agent.md",
                     "agents/comment-sicko.md", "skills/pstack-a/SKILL.md",
                     "skills/pstack-b/SKILL.md"):
            path = self.bundle / file
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(file)
        shutil.copy2(SCRIPT, self.bundle / "install.py")
        shutil.copy2(SCRIPT.with_name("pack_files.py"), self.bundle / "pack_files.py")

    def cli(self, *args, ok=True):
        result = subprocess.run([sys.executable, "-I", str(self.bundle / "install.py"), *args],
                                env={**os.environ, "DSH_HOME": str(self.home)},
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0 if ok else 1, result.stderr)

    def test_lifecycle(self):
        self.cli("check", ok=False)
        self.cli("install", "--dry-run")
        self.assertFalse(self.home.exists())
        self.cli("install")
        self.assertTrue(self.link.is_symlink())
        self.cli("install")
        self.cli("check")
        self.link.unlink()
        self.cli("check", ok=False)
        self.cli("install")
        self.assertTrue(self.link.is_dir())
        (self.bundle / "skills/pstack-b/SKILL.md").write_text("upgrade")
        shutil.rmtree(self.bundle / "skills/pstack-a")
        self.cli("install")
        self.assertFalse(os.path.lexists(self.link.with_name("pstack-a")))
        self.assertEqual((self.link / "SKILL.md").read_text(), "upgrade")
        self.cli("uninstall", "--dry-run")
        self.cli("check")
        self.cli("uninstall")
        self.cli("uninstall")
        self.assertFalse(os.path.lexists(self.link))
        self.assertFalse(self.target.exists())

    def test_home_override_and_foreign_files(self):
        self.link.parent.mkdir(parents=True)
        self.link.write_text("keep")
        self.cli("install", ok=False)
        self.assertFalse(self.target.exists())
        self.assertEqual(self.link.read_text(), "keep")
        other = self.home.parent / "other"
        self.cli("install", "--home", str(other))
        self.assertTrue((other / "skills/pstack-a/SKILL.md").is_file())
        self.link.unlink()
        self.target.mkdir()
        self.cli("install", ok=False)
        self.assertTrue(self.target.is_dir())

    def test_protect_local_changes(self):
        self.cli("install")
        (self.link / "SKILL.md").write_text("mine")
        self.cli("install", ok=False)
        self.cli("uninstall", ok=False)
        self.assertEqual((self.link / "SKILL.md").read_text(), "mine")

    def test_detach_native_bundle_before_uninstall(self):
        self.cli("install")
        plugin = self.home / "profiles/headless/node_modules/dsh-pstack-adapters"
        plugin.parent.mkdir(parents=True)
        plugin.symlink_to(self.target, target_is_directory=True)
        self.cli("uninstall", ok=False)
        self.assertTrue((plugin / "cordis.patch.yml").is_file())
        plugin.unlink()
        self.cli("uninstall")
        self.assertFalse(self.target.exists())

    def test_missing_node_modules_still_requires_detaching_referring_profile(self):
        self.cli("install")
        manifest = self.home / "profiles/web/package.json"
        manifest.parent.mkdir(parents=True)
        def reference(value):
            data = {"dependencies": {"dsh-pstack-adapters": value}}
            manifest.write_text(json.dumps(data))
        reference("link:../../pstack-adapters")
        self.cli("uninstall", ok=False)
        self.assertTrue(self.target.exists())
        self.assertTrue(self.link.is_dir())
        manifest.write_text('{"dependencies":null}')
        self.cli("uninstall", ok=False)
        self.assertTrue(self.target.exists())
        reference("link:../../somewhere-else")
        self.cli("uninstall")
        self.assertTrue(manifest.is_file())

    @unittest.skipIf(os.name == "nt", "Windows does not use Unix execute bits")
    def test_restore_script_modes_lost_in_a_zip_extractor(self):
        relative = "skills/pstack-poteto-mode/scripts/worktree-audit.sh"
        source = self.bundle / relative
        source.parent.mkdir(parents=True)
        source.write_text("#!/bin/sh\n")
        (source.parent.parent / "SKILL.md").write_text("test")
        source.chmod(0o644)
        self.cli("install")
        installed = self.target / relative
        self.assertTrue(os.access(installed, os.X_OK))
        self.assertFalse(os.access(source, os.X_OK))
        installed.chmod(0o644)
        self.cli("check", ok=False)
        self.cli("install", "--dry-run")
        self.assertFalse(os.access(installed, os.X_OK))
        self.cli("install")
        self.cli("check")
        self.assertTrue(os.access(installed, os.X_OK))

    def test_untracked_files_are_never_deleted(self):
        self.cli("install")
        for name in (".DS_Store", "._SKILL.md", "node_modules"):
            with self.subTest(name=name):
                extra = self.link / name
                if name == "node_modules":
                    extra.mkdir()
                else:
                    extra.write_text("metadata")
                self.cli("uninstall", ok=False)
                self.assertTrue(extra.exists())
                if extra.is_dir():
                    extra.rmdir()
                else:
                    extra.unlink()
        self.cli("check")

    def test_user_replaced_link(self):
        self.cli("install")
        self.link.unlink()
        self.link.symlink_to(self.bundle)
        self.cli("check", ok=False)
        self.cli("install", ok=False)
        self.cli("uninstall", ok=False)
        self.assertEqual(self.link.readlink(), self.bundle)

    def test_reject_symlinks(self):
        self.home.mkdir()
        self.link.parent.symlink_to(self.bundle)
        self.cli("install", ok=False)
        self.link.parent.unlink()
        (self.bundle / "foreign").symlink_to(self.home)
        self.cli("install", ok=False)
        self.assertFalse(self.target.exists())

    def test_rollback_failed_upgrade(self):
        self.cli("install")
        (self.bundle / "skills/pstack-b").rename(self.bundle / "skills/pstack-c")
        rename = Path.rename

        def fail_swap(path, to):
            if path.name == "bundle" and to == self.target:
                raise OSError("simulated storage failure")
            return rename(path, to)

        with patch.object(Path, "rename", fail_swap), self.assertRaises(OSError):
            installer.manage("install", self.home, self.bundle)
        self.cli("check")
        self.assertTrue((self.link / "SKILL.md").is_file())
        self.assertFalse(os.path.lexists(self.link.with_name("pstack-c")))


if __name__ == "__main__":
    unittest.main()
