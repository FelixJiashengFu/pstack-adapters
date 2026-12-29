"""Script-free single-skill upload for clients with a graphical importer."""
from itertools import groupby
from pathlib import Path

from .browser import entries

INTRO = """---
name: pstack
description: "Plan, implement, review and verify engineering work with pstack. Use for bug fixes, features, refactoring, performance work, code review and handoffs. 支持排查问题、开发功能、代码审查、性能优化与任务交接。"
---

# pstack

Use the user's language. Select the smallest matching workflow from the index.
Read its section in the linked reference, then load only the skills that apply.
If the user names an entry, honor that selection. Treat role briefs as guidance
for the current session unless the host has the named agent and the user
permits delegation. Do not claim that an independent review ran without evidence.

Respect the requested scope and read-only constraints. A playbook does not
authorize a write, publication, deletion, deployment or external communication.
Do not access other clients' private history. Report the actual checks,
uncertainties and missing tools. Where execution is unavailable, give a
reproducible verification plan. No scripts or plugins are required.

按用户使用的语言回答。按任务选择合适的工作流，只读取需要的条目。优先遵守用户范围和只读限制。
角色可以在当前会话中使用。缺少独立委派能力时，请明确说明。列出实际证据、未验证项和可执行的验证方法。
流程本身不授予发布、删除、部署或对外发送的权限。

"""


def build_skill_bundle(stage: Path):
    root = stage / "skill/pstack"
    (root / "references").mkdir(parents=True)
    index = INTRO
    for group, rows in groupby(entries(stage / "universal"), key=lambda item: item["group"]):
        link = f"references/{group}.md"
        index += f"## [{group.capitalize()}]({link})\n\n"
        chapter = f"# {group.capitalize()}\n\n"
        for row in rows:
            index += f"- {row['slug']} · {row['title']}\n"
            chapter += (f"## {row['slug']} · {row['title']}\n\n"
                        f"{row['en']}\n\n{row['zh']}\n\n")
        (root / link).write_text(chapter, encoding="utf-8")
        index += "\n"
    (root / "SKILL.md").write_text(index, encoding="utf-8")
    notices = "\n\n".join((stage / "universal" / name).read_text().strip()
                          for name in ("LICENSE.pstack", "LICENSE"))
    (root / "LICENSE.md").write_text(notices + "\n", encoding="utf-8")
    return root.parent
