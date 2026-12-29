# 安装通用包 · Portable installer

从 [GitHub Releases](https://github.com/FelixJiashengFu/pstack-adapters/releases/latest) 下载 `pstack-universal-版本.zip`。在新目录解压，打开含有 `install.py`、`inventory.json`、`platforms.py` 的目录。安装器使用 Python 3.10 或更高版本的标准库，运行时无需联网、Node.js、管理员权限或 API 密钥。

**项目级安装**适合先试用。指定已经存在的项目根目录，安装器不会修改项目原有的 `AGENTS.md`、全局设置或登录信息。把下面的示例路径替换为你的项目路径。

```sh
python3 install.py list
python3 install.py install codex --project "/path/to/project" --dry-run
python3 install.py install codex --project "/path/to/project"
python3 install.py check codex --project "/path/to/project"
```

**个人级安装**使用当前用户主目录，适用于多个项目。多个平台名可以放在同一条命令里。只选择自己使用的平台。

```sh
python3 install.py install qwen kimi codebuddy --user --dry-run
python3 install.py install qwen kimi codebuddy --user
python3 install.py check qwen kimi codebuddy --user
```

Windows 可用 `py -3` 替换 `python3`，使用本地路径如 `--project "D:\work\demo"`。跨平台安装使用文件复制，不依赖符号链接。PR 状态工具可用 Node.js 24+ 或 Bun 运行，实际查询还需要 GitHub CLI。Windows 可运行 `node <技能目录>/pstack-poteto-mode/scripts/watch-pr/run.ts --help` 查看参数。构建与完整运行时验证面向 macOS 和 Linux。

## 常见选择

| 使用场景 | 目标名 | 要点 |
| --- | --- | --- |
| Claude Code、Cursor | `claude-code`、`cursor` | 与上游插件的命令名称不同。若已安装原版，建议选一套，避免同名角色冲突。 |
| Codex、GitHub Copilot、Gemini CLI | `codex`、`copilot`、`gemini` | Codex 用 TOML 角色，Copilot 项目用 `.github/agents/*.agent.md`。VS Code 优先使用项目级安装。 |
| Qwen Code、Kimi Code、CodeBuddy | `qwen`、`kimi`、`codebuddy` | Kimi 使用当前默认目录 `.kimi-code`，不覆盖旧版的 `.kimi`。 |
| Qoder 与 TRAE | `qoder`、`qoder-cn`、`trae`、`trae-cn` | 国内和国际 IDE 的项目路径相同，个人路径不同。旧版灵码用 `lingma`。 |
| 码道、ZCode、心流、百度 Comate | `codearts`、`zcode`、`iflow`、`comate` | 前三者有角色文件。Comate 使用技能内的角色说明。 |
| 共享技能目录 | `universal` | 写入 `.agents/skills`。适用于支持该约定的其他助手。 |
| DeepSeek Harness、Google Antigravity | 单独下载对应 ZIP | 这两个包使用各自的插件生命周期。 |

查看[完整平台清单与来源](https://github.com/FelixJiashengFu/pstack-adapters/blob/main/docs/platforms.md)。个人级路径按宿主默认主目录布局生成。若你重定向了配置目录，优先使用项目级安装。部分客户端还会扫描其他平台的技能目录。发现重复条目时保留一份，让同一客户端只发现一种来源。

## 验收

从 0.2.2 起，省略 `check` 后的平台名可以一次检查该作用域中的全部已登记目标。检查只读，会汇总缺失、过期、本地变动和 Unix 启动脚本权限异常。确认内容没有本地变动后，再次执行对应目标的 `install` 可以修复执行权限。

```sh
python3 install.py check --project "/path/to/project"
python3 install.py check --user
```

1. 运行 `check` 核对已登记的文件内容。再重启助手或在可信项目中新建会话。
2. 搜索 `pstack-poteto-help`，要求它推荐一个工作流。主入口是 `pstack-poteto-mode`，设置用 `pstack-setup`。Codex 可以使用 `$pstack-poteto-mode`，Pi 可以使用 `/skill:pstack-poteto-mode`。其他客户端可直接输入技能全名。
3. 支持命名代理时，再核对 `poteto-agent` 和 `comment-sicko`。先试一条只读任务。只有宿主显示真实子任务和结果，才算验证过委派。

> 请让 poteto-agent 只读追踪温度转换函数的输入和输出。让 comment-sicko 只读审查该函数附近的注释，保留单位和校准假设。分别报告证据，不改文件。如果无法委派，请直接说明。

需要保留已有同名角色时，首次安装可追加 `--skills-only`。该选项跳过新增角色，已安装的角色保持原样。稍后再次执行常规安装可以补齐角色。只读要求属于提示词，文件权限由客户端和操作系统控制。

## 更新、卸载与恢复

将新版本解压到新目录，对原目标和原作用域再次执行 `install`。安装器将声明的文件内容与本地摘要比较，保留未变更的安装。若某个技能目录整体缺失，可通过重复安装恢复。若目录内只有部分文件被修改或删除，请先保全自己的改动。

```sh
python3 install.py uninstall codex --project "/path/to/project" --dry-run
python3 install.py uninstall codex --project "/path/to/project"
python3 install.py uninstall qwen --user
```

- 保留项目根目录或主目录的 `.pstack-adapters.json`。它记录平台、作用域和相对路径的摘要，不包含密钥。项目级安装如需提交到版本库，应连同收据一起审查。已登记的共享目录在最后一个使用者卸载后才移除。
- 安装时忽略解压包里的常见系统元数据。安装完成后，额外文件即使由 Finder 生成也会触发保护。旧版 PR 工具若曾生成 `scripts/node_modules`，先将其移到包外备份，确认数据完整再升级。
- 发现外来同名路径、符号链接、目录联接、额外文件或本地修改时会停止。请先把要保留的内容移到单独的备份目录，确认原安装与备份完整后再重试。不要删除其他客户端的技能。
- 正常写入失败会尝试回滚。进程被强制终止时可能留下 `.pstack-adapters.stage`。先确认安装进程已停止，备份这个目录和收据，对照 `previous/`、`new/` 与目标目录再恢复。遇到不明来源文件请保留副本。
- 需要回到旧版时，用当前版本卸载本次新装的目标，再从对应旧版 Release 安装。DSH 和 Antigravity 使用各自的卸载命令。

## English quick reference

Extract the universal ZIP into its own directory. Run the examples above there using Python 3.10+. Use `list` for target IDs. Choose an existing project root with `--project PATH` or the default home layout with `--user`. The installer requires an explicit scope. Pass `--dry-run` to preview, or `--skills-only` to skip adding agent files. Run `check` without target IDs to check all registered targets for the chosen scope. Use `check` with target IDs to verify just their managed files and then check discovery in a new trusted session.

Keep the receipt. Shared paths stay until their last registered user is removed. On conflicts, back up local edits first. Use the same IDs and scope with `uninstall`. If interrupted, preserve the staging directory and its previous copies before recovery. The two standalone DSH and Antigravity packages have separate installation instructions.
