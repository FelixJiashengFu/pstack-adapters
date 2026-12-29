#!/usr/bin/env python3
"""Build reproducible pstack adapters from a pinned upstream Git tree."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from src.browser import build_browser
from src.platforms import matrix
from src.portable import fingerprint, payload
from src.render import render
from src.skill_bundle import build_skill_bundle

ROOT = Path(__file__).resolve().parent
VERSION = "0.2.2"
UPSTREAM = "https://github.com/cursor/plugins.git"
COMMIT = "21a2ea88a5d73022a8f8079f6a710399e343113b"
TREE = "defc4895e1ba72b7192d051a9560ee9d0c6ad363"


def source_tree(tmp, checkout):
    repo = checkout or tmp / "repo"
    if not checkout:
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "fetch", "-q", "--depth=1", UPSTREAM, COMMIT], check=True)
    git = ["git", "-C", str(repo), "--no-replace-objects"]
    tree = subprocess.check_output(git + ["rev-parse", COMMIT + ":pstack"], text=True).strip()
    if tree != TREE:
        raise ValueError("Unexpected pstack Git tree")
    source = tmp / "source"
    source.mkdir()
    subprocess.run(git + ["archive", "-o", str(tmp / "source.tar"), TREE], check=True)
    subprocess.run(["tar", "-xf", str(tmp / "source.tar"), "-C", str(source)], check=True)
    if (source / "LICENSE").read_bytes() != (ROOT / "LICENSE.pstack").read_bytes():
        raise ValueError("Upstream license changed")
    return source


def make_zip(folder):
    path = folder.with_name(f"pstack-{folder.name}-{VERSION}.zip")
    with zipfile.ZipFile(path, "w") as z:
        for file in sorted(folder.rglob("*")):
            if file.is_file():
                entry = zipfile.ZipInfo(file.relative_to(folder).as_posix())
                entry.create_system = 3
                entry.external_attr = (0o100755 if file.stat().st_mode & 0o111 else 0o100644) << 16
                z.writestr(entry, file.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
    return hashlib.sha256(path.read_bytes()).hexdigest() + "  " + path.name


def build(stage, source):
    checksums = []
    for host in ["antigravity", "dsh", "universal"]:
        out = stage / host
        render(source, out, host)
        for name in ["LICENSE", "LICENSE.pstack"]:
            shutil.copyfile(ROOT / name, out / name)
        info = {"version": VERSION, "host": host, "source": UPSTREAM, "commit": COMMIT,
                "tree": TREE, "pstack": json.loads((source / "plugin.json").read_text())["version"]}
        (out / "upstream.json").write_text(json.dumps(info, indent=2) + "\n")
        if host in {"universal", "dsh"}:
            shutil.copyfile(ROOT / "src/pack_files.py", out / "pack_files.py")
        if host == "universal":
            shutil.copyfile(ROOT / "src/portable.py", out / "install.py")
            shutil.copyfile(ROOT / "src/platforms.py", out / "platforms.py")
            shutil.copyfile(ROOT / "docs/portable.md", out / "README.md")
            (out / "PLATFORMS.md").write_text(matrix(), encoding="utf-8")
            inventory = {k: fingerprint(v) for k, v in payload(out).items()}
            (out / "inventory.json").write_text(json.dumps(inventory, sort_keys=True, indent=2) + "\n")
        elif host == "dsh":
            for name in ["install.py", "dsh.mjs"]:
                shutil.copyfile(ROOT / "src" / name, out / name)
            subprocess.run(["node", str(out / "dsh.mjs"), "build", VERSION], check=True)
        else:
            manifest = {
                "$schema": "https://antigravity.google/schemas/v1/plugin.json",
                "name": "pstack-adapters", "version": VERSION, "displayName": "pstack for Antigravity",
                "description": "60 pstack engineering skills with poteto-agent and comment-sicko.",
                "logo": "assets/icon.svg",
            }
            (out / "plugin.json").write_text(json.dumps(manifest, indent=2) + "\n")
            (out / "assets").mkdir()
            shutil.copyfile(ROOT / "src/icon.svg", out / "assets/icon.svg")
        checksums.append(make_zip(out))
    checksums.append(make_zip(build_skill_bundle(stage)))
    html = build_browser(stage, VERSION)
    checksums.append(make_zip(stage / "web"))
    checksums.append(hashlib.sha256(html.read_bytes()).hexdigest() + "  " + html.name)
    (stage / "SHA256SUMS").write_text("\n".join(checksums) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, help="local cursor/plugins Git repository containing the pinned commit")
    parser.add_argument("--replay-statechart", action="store_true", help="check diagrams against the upstream offline examples")
    args = parser.parse_args()
    output = ROOT / "dist"
    if output.is_symlink() or (output.exists() and not (output / ".pstack-build").is_file()):
        raise SystemExit("Refusing to replace an unmanaged dist path")
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".build-") as temp:
        tmp = Path(temp)
        stage = tmp / "artifacts"
        source = source_tree(tmp, args.checkout)
        build(stage, source)
        if args.replay_statechart:
            subprocess.run([sys.executable, "-B", ROOT / "tests/replay_statechart.py",
                            source, "--pack", stage / "universal"], check=True)
        (stage / ".pstack-build").touch()
        if output.exists():
            output.rename(tmp / "previous")
        stage.rename(output)
    print((output / "SHA256SUMS").read_text(), end="")


if __name__ == "__main__":
    main()
