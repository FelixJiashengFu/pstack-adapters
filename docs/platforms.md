# 平台与安装路径 · Host paths

在通用包中运行 `python3 install.py list` 查看目标名。示例见[安装说明](https://github.com/FelixJiashengFu/pstack-adapters/blob/main/docs/portable.md)。
以下是默认路径。项目路径相对于项目根目录，个人路径相对于当前用户主目录。平台名链接至技能文档或兼容目录表，角色路径链接至对应格式说明。

The portable ZIP supports the targets below. Choose one entry per client. The role column shows the project file for one of two definitions. Inline means the current assistant follows a bundled brief without a registered agent.

## 支持角色文件 · Named roles

| 目标 ID | 平台与依据 | 项目技能 | 个人技能 | 项目角色示例 |
| --- | --- | --- | --- | --- |
| `augment` | [Augment](https://docs.augmentcode.com/jetbrains/using-augment/skills) | `.augment/skills` | `~/.augment/skills` | [`.augment/agents/poteto-agent.md`](https://docs.augmentcode.com/cli/v0/subagents) |
| `claude-code` | [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills` | `~/.claude/skills` | [`.claude/agents/poteto-agent.md`](https://code.claude.com/docs/en/sub-agents) |
| `codearts` | [华为云码道 CodeArts CLI](https://support.huaweicloud.com/usermanual-cli/codeartsagent_cli_0019.html) | `.codeartsdoer/skills` | `~/.codeartsdoer/skills` | [`.codeartsdoer/agents/poteto-agent.md`](https://support.huaweicloud.com/intl/zh-cn/usermanual-cli/codeartsagent_cli_0031.html) |
| `codebuddy` | [腾讯 CodeBuddy Code](https://www.codebuddy.ai/docs/cli/skills) | `.codebuddy/skills` | `~/.codebuddy/skills` | [`.codebuddy/agents/poteto-agent.md`](https://www.codebuddy.cn/docs/cli/sub-agents) |
| `codex` | [OpenAI Codex](https://developers.openai.com/codex/skills/) | `.agents/skills` | `~/.agents/skills` | [`.codex/agents/poteto-agent.toml`](https://developers.openai.com/codex/subagents/) |
| `copilot` | [GitHub Copilot (CLI / VS Code)](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) | `.github/skills` | `~/.copilot/skills` | [`.github/agents/poteto-agent.agent.md`](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli) |
| `cursor` | [Cursor](https://cursor.com/docs/context/skills) | `.cursor/skills` | `~/.cursor/skills` | [`.cursor/agents/poteto-agent.md`](https://cursor.com/docs/context/subagents) |
| `devin` | [Devin CLI / Local](https://docs.devin.ai/desktop/devin-local/customizations) | `.devin/skills` | `~/.config/devin/skills` | [`.devin/agents/poteto-agent.md`](https://docs.devin.ai/cli/subagents) |
| `droid` | [Factory Droid](https://docs.factory.ai/cli/configuration/skills) | `.factory/skills` | `~/.factory/skills` | [`.factory/droids/poteto-agent.md`](https://docs.factory.ai/cli/configuration/custom-droids) |
| `gemini` | [Google Gemini CLI](https://geminicli.com/docs/cli/skills/) | `.gemini/skills` | `~/.gemini/skills` | [`.gemini/agents/poteto-agent.md`](https://geminicli.com/docs/core/subagents/) |
| `iflow` | [心流 iFlow CLI](https://docs.iflow.cn/en/cli/examples/skill/) | `.iflow/skills` | `~/.iflow/skills` | [`.iflow/agents/poteto-agent.md`](https://docs.iflow.cn/cli/features/subagents/) |
| `kilo` | [Kilo Code](https://kilo.ai/docs/customize/skills) | `.kilo/skills` | `~/.kilo/skills` | [`.kilo/agents/poteto-agent.md`](https://kilo.ai/docs/customize/custom-subagents) |
| `kimi` | [Kimi Code CLI](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/skills) | `.kimi-code/skills` | `~/.kimi-code/skills` | [`.kimi-code/agents/poteto-agent.md`](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/agents) |
| `kiro` | [Amazon Kiro CLI](https://kiro.dev/docs/skills/) | `.kiro/skills` | `~/.kiro/skills` | [`.kiro/agents/poteto-agent.json`](https://kiro.dev/docs/custom-agents/) |
| `opencode` | [OpenCode](https://opencode.ai/docs/skills/) | `.opencode/skills` | `~/.config/opencode/skills` | [`.opencode/agents/poteto-agent.md`](https://opencode.ai/docs/agents/) |
| `qoder` | [Qoder](https://docs.qoder.com/cli/Skills) | `.qoder/skills` | `~/.qoder/skills` | [`.qoder/agents/poteto-agent.md`](https://docs.qoder.com/cli/subagent) |
| `qoder-cn` | [Qoder CN](https://docs.qoder.cn/user-guide/skills) | `.qoder/skills` | `~/.qoder-cn/skills` | [`.qoder/agents/poteto-agent.md`](https://docs.qoder.cn/user-guide/custom-agent) |
| `qwen` | [通义千问 Qwen Code](https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/) | `.qwen/skills` | `~/.qwen/skills` | [`.qwen/agents/poteto-agent.md`](https://qwenlm.github.io/qwen-code-docs/en/users/features/sub-agents/) |
| `trae` | [TRAE / TRAE CLI](https://docs.trae.ai/ide/skills) | `.trae/skills` | `~/.trae/skills` | [`.trae/agents/poteto-agent.md`](https://docs.trae.cn/cli_subagents) |
| `trae-cn` | [TRAE 国内版 IDE](https://docs.trae.cn/ide_skills) | `.trae/skills` | `~/.trae-cn/skills` | [`.trae/agents/poteto-agent.md`](https://docs.trae.cn/ide_subagents) |
| `zcode` | [智谱 ZCode](https://zcode.z.ai/en/docs/skill) | `.zcode/skills` | `~/.zcode/skills` | [`.zcode/agents/poteto-agent.md`](https://zcode.z.ai/en/docs/subagents) |

## 技能与角色说明 · Inline roles

| 目标 ID | 平台与依据 | 项目技能 | 个人技能 |
| --- | --- | --- | --- |
| `amp` | [Amp](https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md) | `.agents/skills` | `~/.agents/skills` |
| `cline` | [Cline](https://docs.cline.bot/customization/skills) | `.cline/skills` | `~/.cline/skills` |
| `comate` | [百度 Comate](https://developer.baidu.com/article/detail.html?id=6272460) | `.comate/skills` | `~/.comate/skills` |
| `continue` | [Continue](https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md) | `.continue/skills` | `~/.continue/skills` |
| `crush` | [Crush](https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md) | `.agents/skills` | `~/.agents/skills` |
| `deepagents` | [Deep Agents](https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md) | `.agents/skills` | `~/.agents/skills` |
| `goose` | [Goose](https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md) | `.agents/skills` | `~/.agents/skills` |
| `grok` | [Grok Build Terminal UI](https://cursor.com/docs/context/skills) | `.grok/skills` | `~/.grok/skills` |
| `hermes` | [Hermes Agent](https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md) | `.agents/skills` | `~/.hermes/skills` |
| `junie` | [JetBrains Junie](https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md) | `.agents/skills` | `~/.agents/skills` |
| `lingma` | [通义灵码 (legacy)](https://help.aliyun.com/zh/lingma/guide-for-using-skills) | `.lingma/skills` | `~/.lingma/skills` |
| `minimax` | [MiniMax Code](https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md) | `.agents/skills` | `~/.agents/skills` |
| `openclaw` | [OpenClaw](https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md) | `.agents/skills` | `~/.openclaw/skills` |
| `openhands` | [OpenHands](https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md) | `.agents/skills` | `~/.agents/skills` |
| `pi` | [Pi](https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md) | `.agents/skills` | `~/.agents/skills` |
| `replit` | [Replit](https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md) | `.agents/skills` | — |
| `roo` | [Roo Code](https://docs.roocode.com/features/skills) | `.roo/skills` | `~/.roo/skills` |
| `tabnine` | [Tabnine CLI](https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md) | `.agents/skills` | `~/.agents/skills` |
| `universal` | [Agent Skills](https://agentskills.io/specification) | `.agents/skills` | `~/.agents/skills` |
| `warp` | [Warp](https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md) | `.agents/skills` | `~/.agents/skills` |
| `windsurf` | [Windsurf](https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md) | `.agents/skills` | `~/.agents/skills` |
| `zed` | [Zed](https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md) | `.agents/skills` | `~/.agents/skills` |
| `zencoder` | [Zencoder](https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md) | `.agents/skills` | `~/.agents/skills` |

## 别名 · Aliases

`claude` → `claude-code` · `codearts-agent` → `codearts` · `gemini-cli` → `gemini` · `github-copilot` → `copilot` · `hermes-agent` → `hermes` · `kimi-code-cli` → `kimi` · `kiro-cli` → `kiro` · `minimax-code` → `minimax` · `qwen-code` → `qwen`

## 路径差异 · Notes

- Codex 的个人角色用 `~/.codex/agents`，Kilo 用 `~/.config/kilo/agents`。其他个人角色与表中个人技能同级，Factory 使用 `droids`，其余使用 `agents`。
- Copilot 的个人目录适用于 CLI。VS Code 团队项目使用 `.github`。TRAE 国内 IDE 选 `trae-cn`，使用 `~/.trae` 的 CLI 选 `trae`。
- 多个客户端可共用 `.agents/skills`。兼容目录表来自 [Vercel skills](https://github.com/vercel-labs/skills/blob/d39719a60cc463f507bec94c362b15b2bdd08a4e/docs/agents.md)。支持范围会随宿主版本和工作区信任设置变化。
- DeepSeek Harness 和 Google Antigravity 使用独立包。验证范围见[测试记录](https://github.com/FelixJiashengFu/pstack-adapters/blob/main/docs/verification.md)。
