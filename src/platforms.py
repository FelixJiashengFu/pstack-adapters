"""Portable targets. Roots are relative to a project or home, never from a receipt."""
import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Host:
    title: str
    project: str
    skills_doc: str
    style: str = ""
    agents_doc: str = ""
    user: str | None = None

    def base(self, personal):
        return self.user if personal and self.user is not None else self.project

    def agent_path(self, personal, role):
        base = self.base(personal)
        if self.style == "codex":
            return f".codex/agents/{role}.toml"
        if self.style == "droid":
            return f"{base}/droids/{role}.md"
        if self.project == ".kilo" and personal:
            base = ".config/kilo"
        suffix = {"copilot": ".agent.md", "kiro": ".json"}.get(self.style, ".md")
        return f"{base}/agents/{role}{suffix}"


ROLES = {
    "poteto-agent": "Implement or verify a scoped engineering task using the pstack workflow.",
    "comment-sicko": "Review comments and suppressions. Remove redundant comments only on request.",
}

INDEX = "https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md"
HOSTS = {
    "claude-code": Host("Claude Code", ".claude", "https://code.claude.com/docs/en/skills",
                        "markdown", "https://code.claude.com/docs/en/sub-agents"),
    "codex": Host("OpenAI Codex", ".agents", "https://developers.openai.com/codex/skills/",
                  "codex", "https://developers.openai.com/codex/subagents/"),
    "copilot": Host("GitHub Copilot (CLI / VS Code)", ".github",
                    "https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills",
                    "copilot", "https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli",
                    ".copilot"),
    "cursor": Host("Cursor", ".cursor", "https://cursor.com/docs/context/skills",
                   "markdown", "https://cursor.com/docs/context/subagents"),
    "devin": Host("Devin CLI / Local", ".devin", "https://docs.devin.ai/desktop/devin-local/customizations",
                  "markdown", "https://docs.devin.ai/cli/subagents", ".config/devin"),
    "droid": Host("Factory Droid", ".factory", "https://docs.factory.ai/cli/configuration/skills",
                  "droid", "https://docs.factory.ai/cli/configuration/custom-droids"),
    "gemini": Host("Google Gemini CLI", ".gemini", "https://geminicli.com/docs/cli/skills/",
                   "markdown", "https://geminicli.com/docs/core/subagents/"),
    "kiro": Host("Amazon Kiro CLI", ".kiro", "https://kiro.dev/docs/skills/",
                 "kiro", "https://kiro.dev/docs/custom-agents/"),
    "opencode": Host("OpenCode", ".opencode", "https://opencode.ai/docs/skills/",
                     "subagent", "https://opencode.ai/docs/agents/", ".config/opencode"),
    "codearts": Host("华为云码道 CodeArts CLI", ".codeartsdoer",
                     "https://support.huaweicloud.com/usermanual-cli/codeartsagent_cli_0019.html",
                     "subagent", "https://support.huaweicloud.com/intl/zh-cn/usermanual-cli/codeartsagent_cli_0031.html"),
    "codebuddy": Host("腾讯 CodeBuddy Code", ".codebuddy", "https://www.codebuddy.ai/docs/cli/skills",
                      "markdown", "https://www.codebuddy.cn/docs/cli/sub-agents"),
    "kimi": Host("Kimi Code CLI", ".kimi-code", "https://www.kimi.com/code/docs/en/kimi-code-cli/customization/skills",
                 "markdown", "https://www.kimi.com/code/docs/en/kimi-code-cli/customization/agents"),
    "qoder": Host("Qoder", ".qoder", "https://docs.qoder.com/cli/Skills",
                  "markdown", "https://docs.qoder.com/cli/subagent"),
    "qoder-cn": Host("Qoder CN", ".qoder", "https://docs.qoder.cn/user-guide/skills",
                     "markdown", "https://docs.qoder.cn/user-guide/custom-agent", ".qoder-cn"),
    "qwen": Host("通义千问 Qwen Code", ".qwen", "https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/",
                 "markdown", "https://qwenlm.github.io/qwen-code-docs/en/users/features/sub-agents/"),
    "trae": Host("TRAE / TRAE CLI", ".trae", "https://docs.trae.ai/ide/skills",
                 "markdown", "https://docs.trae.cn/cli_subagents"),
    "trae-cn": Host("TRAE 国内版 IDE", ".trae", "https://docs.trae.cn/ide_skills",
                    "markdown", "https://docs.trae.cn/ide_subagents", ".trae-cn"),
    "zcode": Host("智谱 ZCode", ".zcode", "https://zcode.z.ai/en/docs/skill",
                  "markdown", "https://zcode.z.ai/en/docs/subagents"),
    "augment": Host("Augment", ".augment", "https://docs.augmentcode.com/jetbrains/using-augment/skills",
                    "markdown", "https://docs.augmentcode.com/cli/v0/subagents"),
    "cline": Host("Cline", ".cline", "https://docs.cline.bot/customization/skills"),
    "comate": Host("百度 Comate", ".comate", "https://developer.baidu.com/article/detail.html?id=6272460"),
    "continue": Host("Continue", ".continue", INDEX),
    "grok": Host("Grok Build Terminal UI", ".grok", "https://cursor.com/docs/context/skills"),
    "hermes": Host("Hermes Agent", ".agents", INDEX, user=".hermes"),
    "iflow": Host("心流 iFlow CLI", ".iflow", "https://docs.iflow.cn/en/cli/examples/skill/",
                  "iflow", "https://docs.iflow.cn/cli/features/subagents/"),
    "kilo": Host("Kilo Code", ".kilo", "https://kilo.ai/docs/customize/skills",
                 "subagent", "https://kilo.ai/docs/customize/custom-subagents"),
    "lingma": Host("通义灵码 (legacy)", ".lingma", "https://help.aliyun.com/zh/lingma/guide-for-using-skills"),
    "openclaw": Host("OpenClaw", ".agents", INDEX, user=".openclaw"),
    "replit": Host("Replit", ".agents", INDEX, user=""),
    "roo": Host("Roo Code", ".roo", "https://docs.roocode.com/features/skills"),
    "universal": Host("Agent Skills", ".agents", "https://agentskills.io/specification"),
}

# These clients can share a single installation, including with Codex.
SHARED = {
    "amp": "Amp", "crush": "Crush", "deepagents": "Deep Agents",
    "goose": "Goose", "junie": "JetBrains Junie", "minimax": "MiniMax Code",
    "openhands": "OpenHands", "pi": "Pi", "tabnine": "Tabnine CLI",
    "warp": "Warp", "windsurf": "Windsurf", "zed": "Zed", "zencoder": "Zencoder",
}
HOSTS.update({key: Host(title, ".agents", INDEX) for key, title in SHARED.items()})
ALIASES = {
    "claude": "claude-code", "github-copilot": "copilot", "gemini-cli": "gemini",
    "kiro-cli": "kiro", "kimi-code-cli": "kimi", "codearts-agent": "codearts",
    "hermes-agent": "hermes", "qwen-code": "qwen", "minimax-code": "minimax",
}


def agent_text(host, personal, role, prompt):
    description = ROLES[role]
    if host.style == "iflow":
        return (f"---\nagentType: {role}\nwhenToUse: {json.dumps(description)}\n"
                f"proactive: false\n---\n\n{prompt}")
    if host.style == "codex":
        return (f'name = "{role}"\ndescription = {json.dumps(description)}\n'
                f'developer_instructions = {json.dumps(prompt, ensure_ascii=False)}\n')
    if host.style == "kiro":
        root = "~/" if personal else ""
        fields = {"name": role, "description": description, "prompt": prompt,
                  "resources": [f"skill://{root}.kiro/skills/pstack-*/SKILL.md"]}
        return json.dumps(fields, indent=2, ensure_ascii=False) + "\n"
    header = "mode: subagent" if host.style == "subagent" else f"name: {role}"
    return f"---\n{header}\ndescription: {json.dumps(description)}\n---\n\n{prompt}"


def matrix():
    lines = [
        "# 平台与安装路径 · Host paths",
        "",
        "在通用包中运行 `python3 install.py list` 查看目标名。示例见[安装说明](https://github.com/FelixJiashengFu/pstack-adapters/blob/main/docs/portable.md)。",
        "以下是默认路径。项目路径相对于项目根目录，个人路径相对于当前用户主目录。平台名链接至技能文档或兼容目录表，角色路径链接至对应格式说明。",
        "",
        ("The portable ZIP supports the targets below. Choose one entry per client. "
         "The role column shows the project file for one of two definitions. "
         "Inline means the current assistant follows a bundled brief without a registered agent."),
        "",
        "## 支持角色文件 · Named roles",
        "",
        "| 目标 ID | 平台与依据 | 项目技能 | 个人技能 | 项目角色示例 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for native in (True, False):
        if not native:
            lines += ["", "## 技能与角色说明 · Inline roles", "",
                      "| 目标 ID | 平台与依据 | 项目技能 | 个人技能 |", "| --- | --- | --- | --- |"]
        for key, host in sorted(HOSTS.items()):
            if bool(host.style) != native:
                continue
            user = f"`~/{host.base(True)}/skills`" if host.base(True) else "—"
            link = f"[{host.title}]({host.skills_doc})"
            row = f"| `{key}` | {link} | `{host.project}/skills` | {user} |"
            if native:
                row += f" [`{host.agent_path(False, 'poteto-agent')}`]({host.agents_doc}) |"
            lines.append(row)
    lines += [
        "", "## 别名 · Aliases", "",
        " · ".join(f"`{alias}` → `{key}`" for alias, key in sorted(ALIASES.items())),
        "", "## 路径差异 · Notes", "",
        "- Codex 的个人角色用 `~/.codex/agents`，Kilo 用 `~/.config/kilo/agents`。其他个人角色与表中个人技能同级，Factory 使用 `droids`，其余使用 `agents`。",
        "- Copilot 的个人目录适用于 CLI。VS Code 团队项目使用 `.github`。TRAE 国内 IDE 选 `trae-cn`，使用 `~/.trae` 的 CLI 选 `trae`。",
        "- 多个客户端可共用 `.agents/skills`。兼容目录表来自 [Vercel skills](" + INDEX + ")。支持范围会随宿主版本和工作区信任设置变化。",
        "- DeepSeek Harness 和 Google Antigravity 使用独立包。验证范围见[测试记录](https://github.com/FelixJiashengFu/pstack-adapters/blob/main/docs/verification.md)。",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(matrix(), end="")
