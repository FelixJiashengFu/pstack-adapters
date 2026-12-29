"""Build an offline, standalone browser edition from the exact portable pack."""
import base64
import hashlib
import json
import re
import shutil
from pathlib import Path

from .platforms import HOSTS, ROLES
from .render import host_note

WEB = Path(__file__).resolve().parents[1] / "web"
STATIC = ("icon-192.png", "icon-512.png", "manifest.webmanifest")
GROUPS = ("playbooks", "skills", "principles", "roles")
TITLES = {
    "bug-fix": "Fix a bug", "perf-issue": "Performance issue", "hillclimb": "Optimize a metric",
    "interrogate": "Code review", "how": "How it works", "why": "Why it works this way",
    "bro": "Plain language", "ketchup": "Progress update", "ketchup-video": "Video update",
    "poteto-mode": "Poteto mode", "poteto-help": "Find a skill", "tdd": "Test-driven development",
    "typescript-best-practices": "TypeScript best practices", "opening-a-pr": "Open a PR",
    "eval": "Evaluate alternatives", "make-bot-ui": "Build a bot UI", "worktree-cleanup": "Audit worktrees",
    "autopilot-stack": "Prepare a PR stack", "autopilot-full": "Independent PRs",
}


def entries(pack):
    skills = pack / "skills"
    samples = {}
    for line in (WEB / "examples.txt").read_text(encoding="utf-8").splitlines():
        name, sample_zh, sample_en = line.split("|")
        if name in samples or not sample_zh.strip() or not sample_en.strip():
            raise ValueError(f"Invalid example: {name}")
        samples[name] = [sample_zh, sample_en]
    plays = skills / "pstack-poteto-mode/playbooks"
    files = {"playbooks": {p.stem: p for p in plays.glob("*.md")},
             "roles": {name: pack / f"agents/{name}.md" for name in ROLES},
             "skills": {}, "principles": {}}
    for path in skills.glob("*/SKILL.md"):
        name = path.parent.name.removeprefix("pstack-")
        group = "principles" if name.startswith("principle-") else "skills"
        files[group][name.removeprefix("principle-")] = path
    for group in GROUPS:
        for line in (WEB / f"{group}.txt").read_text(encoding="utf-8").splitlines():
            name, title, summary, zh, en = line.split("|")
            path = files[group].pop(name)
            content = path.read_text(encoding="utf-8")
            if group in ("skills", "principles"):
                content = content.split("---", 2)[-1].strip()
            slug = name if group in ("roles", "playbooks") else path.parent.name
            yield {
                "group": "skills" if group == "principles" else group,
                "slug": slug, "title": title, "summary": summary, "zh": zh, "en": en,
                "full": content.strip(),
                "example": samples.pop(name),
                "english": TITLES.get(name, name.replace("-", " ").capitalize()),
            }
        if files[group]:
            raise ValueError(f"Missing translations: {list(files[group])}")
    if samples:
        raise ValueError(f"Unused examples: {list(samples)}")


def browser_library(pack):
    items = list(entries(pack))
    notes = {}
    for item in items:
        if item["group"] != "skills":
            continue
        key = item["slug"].removeprefix("pstack-")
        prefix = host_note("universal", "setup-pstack" if key == "setup" else key) + "\n\n"
        if not item["full"].startswith(prefix):
            raise ValueError(f"Unexpected host instructions in {key}")
        item["note"] = notes.setdefault(prefix, len(notes))
        item["full"] = item["full"].removeprefix(prefix)
    return {"items": items, "notes": list(notes)}


def build_browser(stage, version):
    out = stage / "web"
    out.mkdir(exist_ok=True)
    data = {
        **browser_library(stage / "universal"),
        "hosts": [[key, host.title, bool(host.style)] for key, host in sorted(HOSTS.items())],
        "license": "\n\n".join((stage / "universal" / name).read_text().strip()
                               for name in ("LICENSE.pstack", "LICENSE")),
    }
    logo = (WEB.parent / "src/icon.svg").read_bytes()
    assets = {
        "VERSION": version,
        "LOGO": logo.decode(),
        "FAVICON": base64.b64encode(logo).decode("ascii"),
        "STYLES": (WEB / "style.css").read_text(),
        "LIBRARY": json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"),
        "SCRIPT": (WEB / "app.js").read_text(),
    }
    template = (WEB / "index.html").read_text()
    page = re.sub(r"@@([A-Z]+)@@", lambda m: assets[m[1]], template)
    (out / "index.html").write_text(page, encoding="utf-8")
    (out / "icon.svg").write_bytes(logo)
    for name in STATIC:
        shutil.copyfile(WEB / name, out / name)
    cached = ("index.html", "icon.svg", *STATIC)
    worker = (WEB / "sw.js").read_text().replace("'@@ASSETS@@'", json.dumps(cached))
    digest = hashlib.sha256(worker.encode("utf-8"))
    for name in cached:
        digest.update((out / name).read_bytes())
    (out / "sw.js").write_text(worker.replace("@@HASH@@", digest.hexdigest()[:16]))
    (out / ".nojekyll").touch()
    standalone = stage / f"pstack-browser-{version}.html"
    shutil.copyfile(out / "index.html", standalone)
    return standalone
