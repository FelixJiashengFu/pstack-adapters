#!/usr/bin/env python3
"""Manage a self-contained pstack package and its DSH skill links."""

import argparse
import hashlib
import os
import shutil
import sys
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory

RECEIPT = ".pstack-adapters.sha256"
REQUIRED = ("install.py", "dsh.mjs", "cordis.patch.yml",
            "agents/poteto-agent.md", "agents/comment-sicko.md")


def inspect_bundle(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f"Expected a plain package directory at {root}")
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not (path.is_dir() or path.is_file()):
            raise ValueError(f"Unsupported package entry: {path}")
        if path == root / RECEIPT:
            continue
        digest.update(path.relative_to(root).as_posix().encode() + b"\0")
        if path.is_file():
            digest.update(b"F" + hashlib.sha256(path.read_bytes()).digest())
        else:
            digest.update(b"D")
    for entry in REQUIRED:
        if not (root / entry).is_file():
            raise ValueError(f"Incomplete package, missing {entry}")
    names = {p.name for p in (root / "skills").glob("pstack-*") if p.is_dir()}
    if not names or any(not (root / "skills" / n / "SKILL.md").is_file() for n in names):
        raise ValueError("Expected skills/pstack-*/SKILL.md")
    return digest.hexdigest(), names


def manage(action, home, source, dry_run=False):
    home = home.expanduser().resolve()
    target = home / "pstack-adapters"
    skills = home / "skills"
    backup = home / ".pstack-adapters.previous"
    if os.path.lexists(backup):
        raise ValueError(f"Check the previous backup before continuing: {backup}")
    if skills.is_symlink() or (skills.exists() and not skills.is_dir()):
        raise ValueError(f"Expected a plain skills directory at {skills}")

    old_hash, old = None, set()
    if os.path.lexists(target):
        receipt = target / RECEIPT
        if target.is_symlink() or receipt.is_symlink() or not receipt.is_file():
            raise ValueError(f"Refusing to replace an unmanaged path: {target}")
        old_hash, old = inspect_bundle(target)
        if receipt.read_text().strip() != old_hash:
            raise ValueError(
                f"Local changes detected in {target}. Move edits and generated files "
                "(including Finder metadata and node_modules) to a safe location before retrying."
            )

    if action == "install":
        source = source.resolve()
        if source in home.parents or source == home or target in source.parents:
            raise ValueError("Package and installation paths overlap")
        new_hash, new = inspect_bundle(source)
    elif action == "check":
        if not old:
            raise ValueError(f"Not installed in {home}")
        new_hash, new = old_hash, old
    elif action == "uninstall":
        if old:
            for plugin in (home / "profiles").glob("*/node_modules/dsh-pstack-adapters"):
                if plugin.is_symlink() and plugin.resolve() == target:
                    profile = plugin.parent.parent.name
                    raise ValueError(f"Detach dsh-pstack-adapters from profile {profile} first")
        new_hash, new = None, set()
    else:
        raise ValueError(f"Unknown action: {action}")

    present = set()
    for name in sorted(old | new):
        link = skills / name
        if os.path.lexists(link):
            expected = target / "skills" / name
            if name not in old or not link.is_symlink() or link.readlink() != expected:
                raise ValueError(f"Unmanaged skill path: {link}")
            present.add(name)
    if action == "check" and present != new:
        raise ValueError(f"Missing links: {sorted(new - present)}")

    count = len(old) if action == "uninstall" else len(new)
    print(f"{'Dry run: ' if dry_run else ''}{action} {target} ({count} skills)")
    if new:
        print(f'Optional DSH overlay: --patch "{target / "cordis.patch.yml"}"')
    if dry_run or (old_hash == new_hash and new == present):
        return

    home.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=home, prefix=".pstack-stage-") as tmp, ExitStack() as undo:
        staged = Path(tmp) / "bundle"
        if new and old_hash != new_hash:
            shutil.copytree(source, staged, symlinks=True)
            if inspect_bundle(staged) != (new_hash, new):
                raise ValueError("The package changed while being copied")
            (staged / RECEIPT).write_text(new_hash + "\n")

        if new and not skills.exists():
            skills.mkdir()
            undo.callback(skills.rmdir)
        for name in sorted(new - present):
            link = skills / name
            link.symlink_to(target / "skills" / name, target_is_directory=True)
            undo.callback(link.unlink)
        for name in sorted(present - new):
            link = skills / name
            link.unlink()
            undo.callback(link.symlink_to, target / "skills" / name, target_is_directory=True)
        if old_hash != new_hash:
            if old:
                target.rename(backup)
                undo.callback(backup.rename, target)
                if inspect_bundle(backup) != (old_hash, old):
                    raise ValueError("Installed files changed during the operation")
            if new:
                staged.rename(target)
        undo.pop_all()
    if old and old_hash != new_hash:
        shutil.rmtree(backup)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["install", "check", "uninstall"])
    parser.add_argument("--home", type=Path, default=os.getenv("DSH_HOME") or Path.home() / ".dsh")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        manage(args.action, args.home, Path(__file__).resolve().parent, args.dry_run)
    except (ValueError, OSError) as error:
        sys.exit(f"pstack: {error}")


if __name__ == "__main__":
    main()
