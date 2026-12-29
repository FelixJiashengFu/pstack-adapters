# pstack adapters

[![Checks](https://github.com/FelixJiashengFu/pstack-adapters/actions/workflows/test.yml/badge.svg)](https://github.com/FelixJiashengFu/pstack-adapters/actions/workflows/test.yml)
[![MIT](https://img.shields.io/badge/license-MIT-147563)](LICENSE)
[![Upstream](https://img.shields.io/badge/pstack-0.15.51-21395e)](https://github.com/cursor/plugins/tree/21a2ea88a5d73022a8f8079f6a710399e343113b/pstack)
[English](docs/en.md) · [平台清单](docs/platforms.md) · [验证记录](docs/verification.md)

将 [Lauren Tan（@poteto）的 pstack](https://github.com/cursor/plugins/tree/main/pstack) 带到你常用的 AI 助手。**60 个工程技能、22 套工作流、2 个角色**。可以在手机上复制一段指令，也可以把整套技能装进项目。

**[在浏览器打开](https://felixjiashengfu.github.io/pstack-adapters/) · [下载安装包](https://github.com/FelixJiashengFu/pstack-adapters/releases/latest) · [查看安装和卸载方法](docs/portable.md)**

## 手机上直接用

<table>
<tr>
<td width="260"><a href="https://felixjiashengfu.github.io/pstack-adapters/"><img src="docs/images/phone.png" width="240" alt="手机端修复 Bug 示例，包含任务输入、只读开关、提示词预览和复制按钮"></a></td>
<td valign="top">

### 扫码打开工作流

<a href="https://felixjiashengfu.github.io/pstack-adapters/"><img src="docs/images/open.png" width="154" alt="打开 pstack 工程工作流的二维码"></a>

1. 用荣耀 MagicOS、HarmonyOS、HarmonyOS NEXT 或其他现代浏览器打开页面。
2. 在「目录」里搜索任务，或直接选择 [修复 Bug](https://felixjiashengfu.github.io/pstack-adapters/#bug-fix)、[开发功能](https://felixjiashengfu.github.io/pstack-adapters/#feature)、[代码审查](https://felixjiashengfu.github.io/pstack-adapters/#pstack-interrogate)。
3. 填写任务，使用「通用对话」生成完整简版提示词。若目标编程助手已装技能，选「已装 pstack」。
4. 复制到你选择的助手。剪贴板受限时可长按预览框复制，或导出 TXT。

84 个条目都有独立的中英文示例。支持只读要求、收藏和完整英文指令。手机返回键优先关闭目录或使用指南。网页本地处理任务文本，无需 API 密钥。不会替你调用模型或执行代码。

</td>
</tr>
</table>

联网打开一次，点「使用指南」，看到「已缓存 · 可离线使用」后即可断网重开。支持添加到主屏幕的浏览器可从菜单将网页固定到桌面。也可以保存[单文件 HTML](https://github.com/FelixJiashengFu/pstack-adapters/releases/download/v0.2.2/pstack-browser-0.2.2.html)，用允许本地网页运行脚本的浏览器打开。移动端通过浏览器适配，尚未在荣耀或鸿蒙真机逐一验收。未发布 APK、HAP 或系统助手原生插件。

## 选哪个包

| 你想做什么 | 下载 | 包含内容 |
| --- | --- | --- |
| 在自己的 HTTPS 站点部署网页版 | [静态站点包](https://github.com/FelixJiashengFu/pstack-adapters/releases/download/v0.2.2/pstack-web-0.2.2.zip) | 解压后将所有文件放在同一目录。含离线缓存脚本，可从收藏的工作流链接断网重开。 |
| 在电脑上安装一个或多个编程助手 | [通用安装包](https://github.com/FelixJiashengFu/pstack-adapters/releases/download/v0.2.2/pstack-universal-0.2.2.zip) | 44 个安装选项，含通用目录。21 项生成原生角色文件，其他选项使用技能里的角色说明。 |
| 在支持上传技能的界面中导入 | [单技能 ZIP](https://github.com/FelixJiashengFu/pstack-adapters/releases/download/v0.2.2/pstack-skill-0.2.2.zip) | 一个 `pstack` 技能，附 84 份双语简版指令。纯 Markdown，无脚本。 |
| 使用 DeepSeek Harness | [DSH 插件](https://github.com/FelixJiashengFu/pstack-adapters/releases/download/v0.2.2/pstack-dsh-0.2.2.zip) | 两个 Agent Preset 和独立的 `pstack_delegate`。[操作指南](docs/dsh.md) |
| 使用 Google Antigravity | [Antigravity 插件](https://github.com/FelixJiashengFu/pstack-adapters/releases/download/v0.2.2/pstack-antigravity-0.2.2.zip) | 两个可选择或由 `invoke_subagent` 调用的角色。[操作指南](docs/antigravity.md) |

下载后对照 [SHA256SUMS](https://github.com/FelixJiashengFu/pstack-adapters/releases/download/v0.2.2/SHA256SUMS)。在 macOS 用 `shasum -a 256 文件名`，Linux 用 `sha256sum 文件名`，Windows 用 `Get-FileHash 文件名`。

**带上传入口的助手**可以按 [Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)、[ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)、[腾讯 WorkBuddy](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) 或 [QoderWork](https://help.aliyun.com/zh/lingma/qoderwork-skills) 的当前规则导入单技能包。若界面要求文件夹，选择解压后的 `pstack/`。导入选项取决于版本、账号和管理员策略。未逐一验证这些云端账户。

**普通聊天界面**可以直接粘贴网页生成的指令，例如 DeepSeek、豆包、千问、Kimi、元宝、文心、智谱清言、MiniMax、ChatGPT、Claude、Gemini、Grok，以及接受文本的 YOYO 或小艺对话。助手是否能读文件或运行测试取决于它本身的工具和授权。

## 在编程助手里使用

通用包解压到一个新目录，从包含 `install.py` 的目录运行。需要 Python 3.10+。将路径换成实际项目根目录。

```sh
python3 install.py list
python3 install.py install codex --project "/path/to/project" --dry-run
python3 install.py install codex --project "/path/to/project"
python3 install.py check --project "/path/to/project"
```

- 国内常用入口包括 `qwen`、`kimi`、`trae-cn`、`qoder-cn`、`codebuddy`、`codearts`、`zcode`、`iflow`、`comate`、`minimax`。
- 国际常用入口包括 `claude-code`、`codex`、`cursor`、`copilot`、`gemini`、`kiro`、`opencode`、`droid`、`grok`、`windsurf`。
- 省略平台名的 `check` 会一次检查该作用域中的全部安装。可用 `python3 install.py check --user` 检查个人目录。
- 安装到个人目录时，用 `--user` 替换 `--project "路径"`。首次只添加技能可用 `--skills-only`。更新时重新运行 `install`。卸载时用相同的目标和作用域执行 `uninstall`。
- 共享目录按已登记的平台保留。遇到本地改动、未管理的同名文件或符号链接会停止。请保留收据 `.pstack-adapters.json`。[全部路径、别名和格式](docs/platforms.md) · [冲突与回滚](docs/portable.md)

### 试一条真实任务

> 请用 pstack-poteto-mode 复现温度换算错误。让 poteto-agent 只修改转换函数和相关测试。让 comment-sicko 只读审查改动中的注释，保留校准假设和单位。重跑原用例，报告验证结果。如果无法委派请说明。

| 目标 | 技能 |
| --- | --- |
| 选择工作流、了解能力 | `pstack-poteto-help` |
| 确认工具和工作预算 | `pstack-setup` |
| 调查、修复、开发、验证 | `pstack-poteto-mode` |
| 梳理接口和数据结构 | `pstack-architect` |
| 拆分独立任务，汇总证据 | `pstack-swarm` |
| 审查注释，标出重构建议 | `pstack-no-comments` |
| 比较多个设计或实现 | `pstack-arena` |

完整清单见通用包与两个独立插件里的 `CATALOG.md`。角色提示词用于说明职责，文件权限由宿主决定。只有明确要求清理时才删除冗余注释。源码许可、科研公式、假设、单位、引用和可执行指令应予保留。

## 构建和验证

在 macOS 或 Linux 上准备 Python 3.10+、Node.js 24+、Git 与 tar。首次构建拉取固定的上游提交。已有源码时可使用 `python3 -B build.py --checkout /path/to/cursor-plugins` 离线构建。构建会替换本项目托管的 `dist/`。

```sh
git clone https://github.com/FelixJiashengFu/pstack-adapters.git
cd pstack-adapters
python3 -B build.py
python3 -B -m unittest discover -s tests -v
node --test tests/dsh.test.mjs tests/watcher.test.mjs
```

`dist/web/` 可直接部署为静态站点。通过 `./verify.sh` 和[浏览器复测说明](docs/verification.md) 检查运行时。云端工作区、跨模型比较、后台调度、PR 操作和辅助脚本依赖宿主能力与用户授权。PR 状态工具使用 Node.js 24+ 或 Bun 和 GitHub CLI，在技能目录内不安装 npm 依赖。状态图工具的实际验证仍需对应的 TLC 或 Lean 环境。

## 上游与许可

本项目为独立社区适配，基于 [cursor/plugins@21a2ea8 的 pstack](https://github.com/cursor/plugins/tree/21a2ea88a5d73022a8f8079f6a710399e343113b/pstack)。[Cursor 与 Claude Code 的上游原版](https://github.com/cursor/plugins/blob/21a2ea88a5d73022a8f8079f6a710399e343113b/pstack/README.md)也可直接使用。构建核对 Git 目录树与授权，保留 [Lauren Tan 的 MIT 许可](LICENSE.pstack)。适配代码使用 [MIT](LICENSE)。
