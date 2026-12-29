# 在 DeepSeek Harness 使用 pstack

适用于本地 DeepSeek Harness，简称 DSH。开发验证版本为 `0.4.0-rc.1`，测试环境为 macOS。需要 Python 3.10+、Node.js 24+ 和 DSH。下面的路径以完成构建后的仓库根目录为准。

## 安装技能

```sh
python3 dist/dsh/install.py install --dry-run
python3 dist/dsh/install.py install
python3 dist/dsh/install.py check
PSTACK_DSH="${DSH_HOME:-$HOME/.dsh}/pstack-adapters"
```

安装器将完整目录复制到 `$PSTACK_DSH`，把 `pstack-*` 技能逐个链接到 DSH 用户技能目录。桌面端和 CLI 使用相同的 DSH 主目录时可以共享这些技能。项目中的同名技能优先。首次使用可在技能菜单选择 `pstack-poteto-help`。手动触发的技能可能不会出现在模型自动选择的列表里。

## 启用原生子代理

| 使用方式 | 操作 |
|---|---|
| 桌面端 | 在「插件 → 添加插件」选择本地目录，指向上面的 `$PSTACK_DSH` 实际路径。macOS 文件选择框可按 ⇧⌘G 并输入 `~/.dsh/pstack-adapters`。确认插件已启用后新建会话。 |
| macOS 桌面版命令行 | 应用已初始化且已完全退出时，运行 `node "$PSTACK_DSH/dsh.mjs" install desktop`，调用 /Applications 下应用自带的 CLI。 |
| Web | `node "$PSTACK_DSH/dsh.mjs" install web` |
| Headless | `node "$PSTACK_DSH/dsh.mjs" install headless` |

只需为实际使用的 profile 启用。CLI 使用 DSH 自带的 `dsh plugin --profile` 和软件包管理器添加本地链接，保留现有 profile 的覆盖文件。桌面 profile 由 Electron 独立管理。请勿用 CLI 的 Web profile 代替桌面安装。已有会话可能继续使用旧预设。

临时试用可以给单次 CLI 调用加 `--patch "$PSTACK_DSH/cordis.patch.yml"`。对应 profile 已安装插件时请省略这项，以免重复声明。实际模型调用遵循你在宿主里选择的模型和计费方案。

## 使用与范围

输入「请使用 pstack_delegate 并行调用 poteto-agent 和 comment-sicko。前者检查温度转换，后者检查同一文件的注释，只读审查，等待两份报告。」需要改动代码时请明确可改动的文件和验收方式。

新增工具 `pstack_delegate` 使用原生 `spawn` 后端。原有的 `subagent` 和默认预设保持原样。独立子代理需要完整的任务描述、文件范围和验收条件。下方展示一次调用的参数。

```json
{
  "agent_preset": "comment-sicko",
  "description": "审查注释",
  "prompt": "仅检查 src/temperature.py，报告可删除的冗余注释。不要修改文件。"
}
```

`agent_preset` 允许 `poteto-agent` 和 `comment-sicko`，省略时默认为前者。工具先确认任务启动，完成报告随后回到父会话。两个角色继承宿主的权限策略和模型选择。注释角色没有额外挂载 Bash 工具，但角色指令不构成安全沙箱。若只装技能或宿主未开放委派工具，按技能的兼容说明执行，不能据此认定已调用原生代理。

重新执行安装会检查插件链接。若链接被清理但配置仍指向本安装，重新安装可恢复链接。卸载时先解除各个 profile 的绑定，即使 `node_modules` 中的链接已缺失，配置文件仍可能保留引用。

## 验证

```sh
node dist/dsh/dsh.mjs verify
PSTACK_DSH_INTEGRATION=1 node --test tests/dsh.test.mjs
node tests/probe_presets.mjs dist/dsh
```

1. 使用已安装的 DSH CLI 所属模块，逐一发现并读取 60 个技能。在临时目录合并 Web 和 Headless 配置，检查预设正文、工具名和允许列表。
2. 在临时 DSH 主目录给两个 profile 分别重复安装、卸载，核对其他覆盖配置保持原样。需要本地可用的 pnpm。
3. 使用真实 Headless 运行时和回环地址上的模拟模型检查两次子代理启动、各自的提示词和完成消息。此测试不调用付费模型，不评估回答质量，也不验证桌面端界面。

若验证工具找不到 `@deepseek-ai/dsh-skill-filesystem`，确认 PATH 上的 `dsh` 指向 npm 安装的 `@deepseek-ai/dsh`，而非桌面应用的命令转发器。

## 升级和卸载

升级时从新构建目录再次执行技能安装及检查，再重载已安装插件并开启新会话。若安装器报告本地修改，先保留自己的改动。卸载时先在桌面插件页移除本地插件，或在 macOS 退出应用后执行 `node "$PSTACK_DSH/dsh.mjs" uninstall desktop`，再从启用过的 CLI profile 解绑，最后清理技能和副本。

```sh
PSTACK_DSH="${DSH_HOME:-$HOME/.dsh}/pstack-adapters"
node "$PSTACK_DSH/dsh.mjs" uninstall web
node "$PSTACK_DSH/dsh.mjs" uninstall headless
python3 dist/dsh/install.py uninstall
```

参考 [DSH 上游仓库](https://github.com/deepseek-ai/deepseek-harness) 及已安装包内的 `dsh-agent-preset`、`dsh-tool-subagent` 与 `dsh-skill-filesystem` 说明。
