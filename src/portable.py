#!/usr/bin/env python3
"""Manage pstack skills and named roles offline in a project or in your home directory."""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from contextlib import ExitStack
from pathlib import Path

if __package__:
    from .pack_files import EXECUTABLE, download_metadata, missing_permissions, plain
    from .platforms import ALIASES, HOSTS, ROLES, agent_text
else:
    from operator import itemgetter
    from runpy import run_path

    folder = Path(__file__).resolve().parent
    EXECUTABLE, download_metadata, missing_permissions, plain = itemgetter(
        "EXECUTABLE", "download_metadata", "missing_permissions", "plain"
    )(run_path(str(folder / "pack_files.py")))
    ALIASES, HOSTS, ROLES, agent_text = itemgetter("ALIASES", "HOSTS", "ROLES", "agent_text")(
        run_path(str(folder / "platforms.py"))
    )

RECEIPT = ".pstack-adapters.json"
STAGE = ".pstack-adapters.stage"
SKILL = re.compile(r"pstack-[a-z0-9]+(?:-[a-z0-9]+)*")


def inspect(path, *, download=False):
    if not plain(path):
        return {"": path.read_bytes()}
    result = {}

    def visit(folder):
        for item in folder.iterdir():
            if download and download_metadata(item):
                continue
            key = item.relative_to(path).as_posix()
            if plain(item):
                result[key] = None
                visit(item)
            else:
                result[key] = item.read_bytes()

    visit(path)
    return result


def fingerprint(files):
    digest = hashlib.sha256()
    for name, content in sorted(files.items()):
        digest.update(name.encode() + b"\0")
        digest.update(b"D" if content is None else b"F" + hashlib.sha256(content).digest())
    return digest.hexdigest()


def payload(bundle):
    skills = bundle / "skills"
    if not plain(skills) or not plain(bundle / "agents"):
        raise ValueError("Expected skills/ and agents/ directories")
    units = {}
    for path in skills.iterdir():
        if download_metadata(path):
            continue
        if not SKILL.fullmatch(path.name):
            raise ValueError(f"Unexpected skill directory: {path}")
        files = inspect(path, download=True)
        if not files.get("SKILL.md"):
            raise ValueError(f"Missing skill: {path}")
        units[path.name] = files
    if len(units) != 60:
        raise ValueError("Expected all 60 pstack skills")
    for role in ROLES:
        units[role] = inspect(bundle / f"agents/{role}.md")
    return units


def load_bundle(bundle):
    units = payload(bundle)
    expected = json.loads((bundle / "inventory.json").read_text(encoding="utf-8"))
    if expected != {k: fingerprint(v) for k, v in units.items()}:
        raise ValueError("Package contents differ from inventory.json. Extract a fresh release.")
    return units


def layout(targets, personal, units):
    result = {}
    for key, agents in sorted(targets.items()):
        host = HOSTS[key]
        base = host.base(personal)
        if not base:
            raise ValueError(f"{key} only supports --project")
        for name in units:
            if name in ROLES:
                if agents:
                    result[host.agent_path(personal, name)] = (host, name)
            else:
                result[f"{base}/skills/{name}"] = (host, name)
    return result


def adapt(host, personal, name, files):
    base = host.base(personal)
    if name in ROLES:
        body = files[""].decode()
        if name == "poteto-agent":
            root = ("~/" if personal else "") + base
            body += f"\nInstalled skill location: {root}/skills/pstack-poteto-mode/SKILL.md\n"
        return {"": agent_text(host, personal, name, body).encode()}
    if base == ".agents":
        return files
    user = host.base(True) if personal or base not in (".trae", ".qoder") else base

    def patch(match):
        return (("~/" + user if match[1] else host.project) + "/skills").encode()

    adapted = {
        path: re.sub(rb"(~/)?\.agents/skills", patch, data)
        if data and path.endswith(".md") and b".agents/skills" in data else data
        for path, data in files.items()
    }
    if not personal and base in (".trae", ".qoder") and b"~/" in adapted["SKILL.md"]:
        note = f"For the CN IDE, use ~/{base}-cn/skills in place of ~/{base}/skills.\n\n"
        adapted["SKILL.md"] = adapted["SKILL.md"].replace(
            b"**Agent Skills**", note.encode() + b"**Agent Skills**", 1)
    return adapted


def receipt_bytes(root):
    path = root / RECEIPT
    if not os.path.lexists(path):
        return None
    if plain(path):
        raise ValueError(f"Expected an installation receipt at {path}")
    return path.read_bytes()


def read_receipt(raw, personal, units):
    if raw is None:
        return {}, {}
    data = json.loads(raw)
    if (not isinstance(data, dict) or data.get("schema") != 1 or data.get("personal") is not personal
            or not isinstance(data.get("targets"), dict) or not isinstance(data.get("hashes"), dict)):
        raise ValueError(f"Unknown receipt or different installation scope: {RECEIPT}")
    targets, hashes = data["targets"], data["hashes"]
    if (not targets or any(key not in HOSTS or type(agents) is not bool or (agents and not HOSTS[key].style)
                           for key, agents in targets.items())
            or hashes.keys() != layout(targets, personal, units).keys()
            or any(not re.fullmatch("[0-9a-f]{64}", str(value)) for value in hashes.values())):
        raise ValueError(f"Invalid installation inventory: {RECEIPT}")
    return targets, hashes


def disk_hash(root, rel):
    path = root
    for part in Path(rel).parts:
        path /= part
        if not os.path.lexists(path):
            return None
        if not plain(path) and path != root / rel:
            raise ValueError(f"Expected a directory: {path}")
    return fingerprint(inspect(path))


def write_unit(path, files):
    if "" in files:
        path.write_bytes(files[""])
        return
    path.mkdir()
    for name, data in sorted(files.items()):
        target = path / name
        if data is None:
            target.mkdir()
        else:
            target.write_bytes(data)
            if f"{path.name}/{name}" in EXECUTABLE:
                target.chmod(0o755)


def apply(root, changes, hashes, state, previous_receipt):
    stage = root / STAGE
    stage.mkdir(mode=0o700)
    try:
        if receipt_bytes(root) != previous_receipt:
            raise ValueError("Installation changed while preparing the update. Retry.")
        for rel, files in changes.items():
            if files is None:
                continue
            path = stage / "new" / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            write_unit(path, files)
            if fingerprint(inspect(path)) != fingerprint(files):
                raise ValueError(f"Staged copy differs: {rel}")
        if state:
            (stage / "receipt").write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        with ExitStack() as restore:
            for rel, files in changes.items():
                dest = root / rel
                backup = stage / "previous" / rel
                if disk_hash(root, rel) != hashes[rel]:
                    raise ValueError(f"Destination changed while staging: {dest}")
                if hashes[rel] is not None:
                    backup.parent.mkdir(parents=True, exist_ok=True)
                    dest.rename(backup)
                    restore.callback(backup.rename, dest)
                    if fingerprint(inspect(backup)) != hashes[rel]:
                        raise ValueError(f"Concurrent edit: {dest}")
                if files is not None:
                    source = stage / "new" / rel
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    source.rename(dest)
                    restore.callback(dest.rename, source)
            if receipt_bytes(root) != previous_receipt:
                raise ValueError("Receipt changed while staging. Review the installation.")
            if state:
                (stage / "receipt").replace(root / RECEIPT)
            else:
                (root / RECEIPT).rename(stage / "receipt")
            restore.pop_all()
    except BaseException:
        previous = stage / "previous"
        if not previous.exists() or not any(p.is_file() or p.is_symlink() for p in previous.rglob("*")):
            shutil.rmtree(stage)
        raise
    shutil.rmtree(stage)


def manage(action, root, personal, keys, units, *, skills_only=False, dry_run=False):
    if not plain(root):
        raise ValueError(f"Expected a project or home directory: {root}")
    if os.path.lexists(root / STAGE):
        raise ValueError(f"Check the unfinished operation before retrying: {root / STAGE}")
    raw = receipt_bytes(root)
    old, hashes = read_receipt(raw, personal, units)
    if action == "check" and not keys:
        keys = set(old)
        if not keys:
            raise ValueError(f"No installed targets in {root}")
    targets = old.copy()
    for key in keys:
        if action == "uninstall":
            targets.pop(key, None)
        elif action == "install":
            targets[key] = old.get(key, False) or (bool(HOSTS[key].style) and not skills_only)
        elif key not in old:
            raise ValueError(f"Not installed: {key}")
    wanted = layout(targets, personal, units)
    requested = layout({key: targets[key] for key in keys if key in targets}, personal, units)
    removed = hashes.keys() - wanted.keys()
    final = {k: v for k, v in hashes.items() if k not in removed}
    changes, actual = {}, {}
    issues = []
    for rel in sorted(requested.keys() | removed):
        try:
            current = disk_hash(root, rel)
        except (OSError, ValueError) as error:
            issues.append(str(error))
            continue
        if current is not None and current != hashes.get(rel):
            issues.append(f"Unmanaged path or local changes: {root / rel}")
            continue
        actual[rel] = current
        if rel in removed:
            if current is not None:
                changes[rel] = None
            continue
        host, name = requested[rel]
        files = adapt(host, personal, name, units[name])
        final[rel] = fingerprint(files)
        outdated = current != final[rel]
        missing = [] if outdated else missing_permissions((root / rel).parent, name)
        if action == "check":
            if outdated:
                issues.append(f"Missing or outdated installation: {root / rel}")
            issues.extend(f"Missing execute permission: {path}" for path in missing)
        elif outdated or missing:
            changes[rel] = files
    if issues:
        raise ValueError("\n".join(issues))

    print(f"{'Dry run: ' if dry_run else ''}{action} {', '.join(sorted(keys))} in {root}")
    for key in sorted(keys):
        host = HOSTS[key]
        base = host.base(personal)
        agents = targets.get(key, old.get(key))
        roles = ", ".join(host.agent_path(personal, role) for role in ROLES) if agents else "inline roles"
        print(f"  {key}: {base}/skills (60 skills), {roles}")
    if action == "check":
        print(f"OK: {len(requested)} managed paths verified")
        return
    print(f"{len(changes)} paths to change; registered targets: {', '.join(sorted(targets)) or 'none'}")
    if dry_run or (not changes and old == targets and hashes == final):
        return
    state = {"schema": 1, "personal": personal, "targets": targets, "hashes": final} if targets else None
    apply(root, changes, actual, state, raw)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    actions = cli.add_subparsers(dest="action", required=True)
    actions.add_parser("list", help="Show target IDs, paths and agent formats")
    for action in ("install", "check", "uninstall"):
        parser = actions.add_parser(action)
        parser.add_argument("targets", nargs="*" if action == "check" else "+",
                            help="target IDs from list (check defaults to all installed targets)")
        scope = parser.add_mutually_exclusive_group(required=True)
        scope.add_argument("--user", action="store_true", help="use the current user's home")
        scope.add_argument("--project", type=Path, metavar="PATH", help="existing project root")
        if action == "install":
            parser.add_argument("--skills-only", action="store_true", help="skip new native role definitions")
        if action != "check":
            parser.add_argument("--dry-run", action="store_true")
    args = cli.parse_args()
    if args.action == "list":
        for key, host in sorted(HOSTS.items()):
            user = f"~/{host.base(True)}/skills" if host.base(True) else "project only"
            print(f"{key:<14} {host.title} | {host.project}/skills | {user} | {host.style or 'inline'}")
        print("Separate releases: dsh, antigravity")
        return
    keys = {ALIASES.get(key, key) for key in args.targets}
    if keys - HOSTS.keys():
        cli.error(f"Unknown target(s): {', '.join(sorted(keys - HOSTS.keys()))}. Run list for choices.")
    bundle = Path(__file__).resolve().parent
    root = Path.home() if args.user else args.project.expanduser().absolute()
    if root.resolve().is_relative_to(bundle):
        cli.error("Choose the actual project directory outside the extracted package.")
    try:
        manage(args.action, root, args.user, keys, load_bundle(bundle),
               skills_only=getattr(args, "skills_only", False), dry_run=getattr(args, "dry_run", False))
    except (ValueError, OSError) as error:
        sys.exit(f"pstack: {error}")


if __name__ == "__main__":
    main()
