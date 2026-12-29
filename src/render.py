"""Translate the pinned pstack skill tree into host-specific packs."""
import json
import re
from pathlib import Path
from shutil import copyfile, copytree

from .platforms import ROLES

HERE = Path(__file__).resolve().parent
DESCRIPTIONS = {
    "poteto-mode": "Coordinate a pstack engineering task. Choose a playbook, delegate scoped work and verify the result.",
    "make-bot-ui": "Build a local bot interface around a user-approved webhook or a test fixture.",
    "setup-pstack": "Check host capabilities and choose a pstack delegation budget for this project.",
    "poteto-help": "Find the right pstack skill, role or playbook for a task.",
    "no-comments": "Review comments or clean up redundant ones while protecting scientific context and executable code.",
}
HISTORY = ("Use only history that this host exposes for this project or an export supplied "
           "by the user. Never search other projects or private client databases. If history "
           "is unavailable, say which evidence is missing and use the current conversation and Git.")
BUDGET = ("Honor the user's current delegation budget. If .pstack/preferences.json exists, read "
          "only max_workers (integer 1 to 8) and review_only (boolean). Ignore all other fields. "
          "Apply the stricter host limits. With review_only true, report without editing. "
          "Default to the inherited model. Do not claim cross-model results unless independently verified.")


def registered(name):
    return "pstack-setup" if name == "setup-pstack" else "pstack-" + name


def host_info(host):
    if host == "universal":
        return ("Agent Skills", ".agents/skills", "~/.agents/skills",
                ("Check the current host's agent list before delegating. If registered, select the "
                "named role with its native tool. Include the goal, file scope, mode and acceptance check. "
                "Otherwise use the matching brief under pstack-poteto-mode/references/roles/ inline. "
                "A slash command in a playbook means to load the named sibling skill by the host's "
                "supported method or read its SKILL.md directly."))
    if host == "dsh":
        return ("DeepSeek Harness", ".dsh/skills", "${DSH_HOME:-$HOME/.dsh}/skills",
                ("Use pstack_delegate with agent_preset, description and prompt. "
                 "Pass a self-contained task with the scope, mode, paths and acceptance check."))
    if host != "antigravity":
        raise ValueError(f"Unknown pack: {host}")
    return ("Google Antigravity", ".agents/skills", "~/.gemini/config/skills",
            ("Use invoke_subagent with the named agent and a self-contained task, scope, "
             "mode, paths and acceptance check. Use only fields in the live tool schema."))


def description(name, front):
    if name in DESCRIPTIONS:
        return DESCRIPTIONS[name]
    value = re.search(r"^description: (.+)$", front, re.MULTILINE)[1]
    if value == ">-":
        return " ".join(s.strip() for s in front.splitlines() if s.startswith("  "))
    return json.loads(value) if value.startswith('"') else value


def host_note(host, name):
    title, project, _, spawn = host_info(host)
    note = (f"**{title}** · Resolve bundled skills as pstack-<name> (setup uses pstack-setup). "
            "Use the current host's permissions and tools. Do not expand scope or assume consent "
            "to publish, change settings, access private history or delete user data.")
    if name in {"poteto-mode", "no-comments", "arena", "swarm", "interrogate",
                "poteto-help", "how", "setup-pstack", "automate-me", "recall"}:
        note += (f"\n\n{spawn} Use poteto-agent for engineering and comment-sicko for comments. "
                 "Only the parent delegates. If unavailable, disclose this and run the scoped step inline. "
                 "Never simulate a completed worker. Choose native isolation when available or separate worktrees. "
                 "Do not pass foreign task flags. Keep a checklist in chat if there is no task tool.\n\n" + BUDGET)
    if name == "poteto-mode":
        note += (f"\n\nCreate project skills in {project}/. A playbook is guidance, not authorization. "
                 "Skip unsupported cloud, bot or scheduling steps with a precise explanation. "
                 "Use the project's tests and available UI tools. Run PR steps only when requested.")
    return note


def adapt_core(text, name):
    if name == "poteto-mode":
        start = text.index("## Autonomy")
        end = text.index("**Fresh subagents by default.**")
        text = text[:start] + (
            "## Subagents\n\nKeep the plan and final checks in the parent. Use the host delegation "
            "instructions above and review each delegate's diff before reporting completion.\n\n"
        ) + text[end:]
        text = text.replace("../<name>/SKILL.md", "../pstack-<name>/SKILL.md")
        text = text.replace("**principle-<title>**", "**pstack-principle-<title>**")
    return text


def translate(text, host, names):
    _, project, personal, _ = host_info(host)
    lines = []
    for line in text.splitlines():
        if line.startswith(("Transcripts live at", "Locate the active workspace's transcripts")):
            line = HISTORY
        elif line.startswith(("3. Pick the runners from", "3. Pick the worker model from")):
            line = "3. " + BUDGET + " For comparisons use at least two independent runs or report the limitation."
        elif line.startswith("After all Phase B candidates complete, spawn"):
            line = ("Use a fresh read-only judge to score candidates against the rubric and recommend a base. "
                    "Disclose whether the judge used a different model.")
        elif line.startswith("Spawn all N workers in one message"):
            line = "Launch independent workers within the host's concurrency limit. Queue remaining tasks."
        elif line.startswith("When a worker must start from"):
            line = "Pass the exact base revision in each brief."
        elif line.startswith("- Before commit"):
            line = "- Before review, use **pstack-no-comments** in review mode unless cleanup was requested."
        elif line.startswith("- Shipping UI / IDE"):
            line = "- Verify the real UI or CLI using available host tools."
        elif line.startswith("2. Pick the wake mechanism"):
            line = "2. Use a host-supported, bounded wait. If no wake mechanism exists, record a checkpoint."
        elif line.startswith("1. Use the **create-skill**"):
            line = f"1. Follow native skill conventions under {project}/<name>/SKILL.md."
        elif line.startswith("At the end of the run, before handing back, check the log"):
            line = "Check the log against accessible evidence. " + HISTORY
        elif line.startswith("1. Locate the prior trail."):
            line = "1. Locate the prior trail. " + HISTORY
        elif line.startswith("6. **Verify manipulation adherence"):
            line = "6. Check candidate adherence and isolation against recorded evidence. " + HISTORY
        lines.append(line)
    text = "\n".join(lines)
    for before, after in [
        ("Run **Opening a PR**.", "Run **Opening a PR** only when the user asked for a PR."),
        ("a Task subagent", "an engineering delegate"),
        ("a Cursor cloud agent", "an isolated engineering delegate"),
        ("`readonly: true`", "a read-only brief"),
        ("Cursor's `/loop` command", "bounded retries with an explicit stop condition"),
        ("`/loop 1h`", "a bounded hourly check if supported and authorized"),
        ("`/loop`", "a bounded verification loop"),
        ("the todolist tool", "the host task list or a checklist in chat"),
        ("Use the `AskQuestion` tool (structured multi-choice)", "Ask a short multiple-choice question"),
        ("`AskQuestion`", "a direct question"),
        ("Invoked at the end of every other playbook.", "Run only when opening a PR is authorized."),
        ("Run `/deslop` from `cursor-team-kit`", "Run the project's quality checks"),
        ("the `deslop` skill from the `cursor-team-kit` plugin (`/deslop`)", "the project's quality checks"),
        ("~/.cursor/skills", personal), (".cursor/skills", project), (".cursor/rules/**", "AGENTS.md"),
        ("Cursor's built-in `create-skill`", "the host's skill authoring guide"),
        ("`CLAUDE.md`, `AGENTS.md`, ", "`CLAUDE.md`, "),
        ("Cursor's built-in babysit skill", "an unrelated monitoring workflow"),
        ("`subagent_type: generalPurpose`", "the poteto-agent role"),
        ("`generalPurpose`", "`poteto-agent`"), ("Task subagent", "engineering delegate"),
        ("`run_in_background: true`", "native scheduling"), ("AskQuestion", "a direct question"),
        ("the `cursor-team-kit` plugin", "an available code quality tool"),
        ("`cursor-team-kit`", "the project's quality checks"),
    ]:
        text = text.replace(before, after)
    text = re.sub(r"`(?:claude-(?:fable|opus)|gemini-4-neon)[-\w]*`", "the inherited model", text)
    text = re.sub(rf"(?<![\w./-])/({names})(?![\w-])", lambda m: "/" + registered(m[1]), text)
    text = re.sub(rf"(?<=\.\./)({names})(?=/)", lambda m: registered(m[1]), text)
    return text + "\n"


def skip_development_files(directory, names):
    folder = Path(directory)
    if folder.name == "scripts" and folder.parent.name == "statechart":
        return {"test", "tsconfig.json"}
    if folder.name == "scripts" and folder.parent.name == "poteto-mode":
        return {"bootstrap.ts", "bun.lock"}
    if folder.name == "watch-pr" and folder.parent.parent.name == "poteto-mode":
        return {name for name in names if name.endswith((".test.ts", ".test-helper.ts", ".compile.ts", "tsconfig.json"))}
    return set()


def package_tools(target):
    scripts = target / "scripts"
    manifest = scripts / "package.json"
    upstream = json.loads(manifest.read_text())
    runtime = {key: upstream[key] for key in ("name", "private", "type")}
    manifest.write_text(json.dumps(runtime, indent=2) + "\n")
    if target.name != "pstack-poteto-mode":
        return

    watcher = scripts / "watch-pr"
    for src, dest in (("watch-pr", "watch-pr"), ("watch-run.ts", "run.ts"), ("watch-options.ts", "options.ts")):
        copyfile(HERE / "overrides" / src, watcher / dest)
    cli = watcher / "cli.ts"
    original = cli.read_text()
    imports = original[original.index("import {\n  GhGitHubReader"):original.index("export interface CliOptions")]
    imports = imports.replace("nonEmpty, parsePrNumber", "nonEmpty")
    body = original[original.index("export interface CliRuntime"):]
    start = body.index("  let options: CliOptions;")
    end = body.index("  const render = options.pretty")
    cli.write_text('import { setTimeout as delay } from "node:timers/promises";\n'
                   'import { readOptions } from "./options.ts";\n'
                   'export { parseArgs } from "./options.ts";\n' + imports + body[:start]
                   + '  const options = readOptions(argv, runtime);\n'
                   '  if (typeof options === "number") return options;\n' + body[end:])


def render(source, out, host):
    out.mkdir(parents=True, exist_ok=True)
    paths = sorted((source / "skills").glob("*/SKILL.md"))
    names = "|".join(re.escape(p.parent.name) for p in paths)
    if len(paths) != 60:
        raise ValueError("Unexpected upstream skill count")
    catalog = ["# pstack skills", ""]
    for skill in paths:
        name = skill.parent.name
        target = out / "skills" / registered(name)
        copytree(skill.parent, target, ignore=skip_development_files)
        if name in {"poteto-mode", "statechart"}:
            package_tools(target)
        _, front, body = skill.read_text().split("---", 2)
        desc = translate(description(name, front), host, names).strip()
        if (HERE / "overrides" / (name + ".md")).is_file():
            body = (HERE / "overrides" / (name + ".md")).read_text()
        else:
            body = adapt_core(body, name)
        if name == "poteto-mode":
            copyfile(HERE / "overrides/worker.md", target / "worker.md")
            copyfile(HERE / "overrides/worktree-cleanup.md", target / "playbooks/worktree-cleanup.md")
            copyfile(HERE / "overrides/worktree-audit.sh", target / "scripts/worktree-audit.sh")
        for file in sorted(target.rglob("*.md")):
            if file.name != "SKILL.md" and "scripts" not in file.relative_to(target).parts:
                file.write_text(translate(file.read_text(), host, names))
        head = f"---\nname: {registered(name)}\ndescription: {json.dumps(desc, ensure_ascii=False)}\n---\n"
        text = head + "\n" + host_note(host, name) + "\n\n" + translate(body.strip(), host, names)
        (target / "SKILL.md").write_text(text)
        catalog.append(f"- [{registered(name)}](skills/{registered(name)}/SKILL.md) — {desc}")
    (out / "CATALOG.md").write_text("\n".join(catalog) + "\n")
    references = out / "skills/pstack-poteto-mode/references"
    (references / "catalog.md").write_text("\n".join(catalog).replace("](skills/", "](../../") + "\n")
    for notice in ("LICENSE", "LICENSE.pstack"):
        copyfile(HERE.parent / notice, references / notice)
    (out / "agents").mkdir()
    for role, desc in ROLES.items():
        body = (HERE / "agents" / (role + ".md")).read_text()
        if host == "antigravity":
            header = (f"---\nname: {role}\ndescription: {json.dumps(desc)}\n"
                      "mainAgent: true\nsubagent: true\nmodel: inherit\n")
            if role == "poteto-agent":
                header += "skills: [../skills/pstack-poteto-mode]\n"
            body = header + "---\n\n" + body
            root = "~/.gemini/config/plugins/pstack-adapters/skills"
        elif host == "dsh":
            root = "${DSH_HOME:-$HOME/.dsh}/pstack-adapters/skills"
        if role == "poteto-agent" and host != "universal":
            body += f"\nDefault installed skill directory on {host_info(host)[0]}: {root}/pstack-poteto-mode/.\n"
        (out / "agents" / (role + ".md")).write_text(body)
        briefs = references / "roles"
        briefs.mkdir(exist_ok=True)
        copyfile(HERE / "agents" / (role + ".md"), briefs / (role + ".md"))
