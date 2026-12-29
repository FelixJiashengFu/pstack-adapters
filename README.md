# pstack adapters

[![Checks](https://github.com/FelixJiashengFu/pstack-adapters/actions/workflows/test.yml/badge.svg)](https://github.com/FelixJiashengFu/pstack-adapters/actions/workflows/test.yml)
[![MIT](https://img.shields.io/badge/license-MIT-147563)](LICENSE)
[![Upstream](https://img.shields.io/badge/pstack-0.15.51-21395e)](https://github.com/cursor/plugins/tree/21a2ea88a5d73022a8f8079f6a710399e343113b/pstack)

把 [Lauren Tan 的 pstack](https://github.com/cursor/plugins/tree/main/pstack) 带到 **DeepSeek Harness** 和 **Google Antigravity**。两端各有 60 个工程技能、22 套任务流程和两个可点名调用的角色。

[下载安装包](https://github.com/FelixJiashengFu/pstack-adapters/releases/latest) · [DSH 安装与卸载](docs/dsh.md) · [Antigravity 安装与卸载](docs/antigravity.md) · [English](docs/en.md)

> 用 poteto-agent 复现并修复温度换算错误。让 comment-sicko 只读审查这次改动的注释，保留校准假设和单位。最后重跑原测试并报告结果。

| 宿主 | 技能入口 | 子代理机制 |
| --- | --- | --- |
| DeepSeek Harness | `pstack-poteto-mode` | 两个原生 Agent Preset，通过 `pstack_delegate` 单独分派，保留已有工具 |
| Google Antigravity | `pstack-poteto-mode` | 两个 Markdown Agent，可以直接选择，也可由 `invoke_subagent` 调用 |

## 快速安装

下载需要的 ZIP，解压到一个新目录。下面的命令均从含有 `plugin.json` 或 `install.py` 的解压目录运行。两个安装包互相独立。

**Antigravity**

```sh
agy plugin validate . --strict --json
agy plugin install "$PWD"
agy agents
```

**DeepSeek Harness**

```sh
python3 install.py install --dry-run
python3 install.py install
python3 install.py check
PSTACK_DSH="${DSH_HOME:-$HOME/.dsh}/pstack-adapters"
node "$PSTACK_DSH/dsh.mjs" install headless
```

最后一行启用 Headless 的子代理。Web 用户将 `headless` 换成 `web`。桌面版可在插件页添加本地目录 `~/.dsh/pstack-adapters`，或在 macOS 退出已初始化的应用后将参数换成 `desktop`。只安装技能不会开启原生委派。

## 先试哪个技能

| 任务 | 技能 |
| --- | --- |
| 选择工作流、了解能力 | `pstack-poteto-help` |
| 设置本次会话的工作量和审查方式 | `pstack-setup` |
| 实现功能、修复回归、检查结果 | `pstack-poteto-mode` |
| 先梳理接口和数据结构 | `pstack-architect` |
| 拆分独立任务，汇总证据 | `pstack-swarm` |
| 审查注释，标出需要重构的代码 | `pstack-no-comments` |
| 比较多个设计或实现 | `pstack-arena` |

完整清单见每个包内的 `CATALOG.md`。需要修改代码时说明范围和验证方式。只做审查时请写明「只读」。角色指令约束行为，实际文件权限由宿主决定。

## 适配范围

- 全部技能加 `pstack-` 前缀，避免覆盖同名技能。两个专用角色保留上游名称并继承宿主模型。
- 按宿主转换委派方法、项目技能目录、跨技能链接和历史记录范围。默认不读取其他客户端的聊天数据库。
- `comment-sicko` 只在明确要求清理时删除冗余注释。科研公式、假设、单位、引用、编译指令和公开契约受到保护。
- 宿主无法独立委派时，提示单代理执行。跨模型比较、云端工作区、后台调度、PR 自动化与外部工具取决于实际权限和可用服务。Bot UI 需要自备授权端点。部分可选脚本还需要 Bun、GitHub CLI 或专用验证工具。
- 本项目为独立社区适配。构建只取固定上游提交中的技能和必要资源，不捆绑其他 Cursor 插件，也不携带个人账户、模型配置或 API 密钥。

## 从源码构建

使用 Python 3.10+、Node.js 24+、Git 与 tar，建议在 macOS 或 Linux 上构建。首次构建从 GitHub 拉取固定提交。也可以通过 `--checkout /path/to/cursor-plugins` 使用已有 Git 对象离线构建。构建会重新生成本项目的 `dist/`，请勿在产物目录内保留手工修改。

```sh
git clone https://github.com/FelixJiashengFu/pstack-adapters.git
cd pstack-adapters
python3 -B build.py
python3 -B -m unittest discover -s tests -v
node --test tests/dsh.test.mjs
```

本机装有 DSH、pnpm、agy 和 shasum 时，可运行 `./verify.sh`。它会检查两个 ZIP、技能及引用、安装和回滚、两个 DSH profile 的组合和卸载、Antigravity 严格校验。DSH 运行时测试使用回环地址上的模拟模型，检查真实子代理分派、角色提示词、技能加载与回传，不消耗付费模型额度。静态检查和模拟测试不代表任意模型的行为质量。

## 来源与授权

适配代码采用 [MIT](LICENSE)。构建以 [cursor/plugins@21a2ea8](https://github.com/cursor/plugins/tree/21a2ea88a5d73022a8f8079f6a710399e343113b/pstack) 为基线，核对目录树和许可证。技能原作者为 Lauren Tan，两个包均保留[上游 MIT 授权](LICENSE.pstack)与版本记录。
