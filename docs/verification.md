# 验证记录 · Verification

本记录覆盖 0.2.x，源码基线为 [pstack 0.15.51](https://github.com/cursor/plugins/tree/21a2ea88a5d73022a8f8079f6a710399e343113b/pstack)。以下区分文件安装、客户端发现、实际加载和模型执行。

## 0.2.2 回归检查

- 从 0.2.1 正式 ZIP 升级到新版，再回退、重装、卸载。分别检查 12 个客户端组合的项目级和个人级路径，保留已有代理和 `AGENTS.md`。DSH 另测安装、升级和回退。
- DSH 分别在 Web 和 Headless 中移除测试链接后重新安装，验证配置和绑定。新旧安装器均用隔离的临时目录。
- 精简三个工程包，保留全部技能、工作流、角色和运行文件。状态图工具使用固定上游的 33 个 TLA+ 和 10 个 Lean 样本回放。对比退出码、报告、图表与记录数据，未重新运行外部证明器。
- PR 查看工具在无 Bun 的环境中验证命令帮助、拒绝无效参数、队列状态和真实 GitHub 只读查询。
- 移动页面复测目录及指南返回键、全角搜索、命令名搜索、示例切换、输入保护和离线准备状态。升级缓存后仍可断网打开带工作流编号的链接。

## 客户端实测

下表汇总 0.2.x 系列实测结果，并非每个客户端都在每个小版本重跑。测试环境为 macOS Apple Silicon，安装操作使用临时目录。没有为测试发送用户项目内容到模型。

| 客户端 | 验证方式 | 观察结果 |
| --- | --- | --- |
| DeepSeek Harness 0.4.0-rc.1 | Web 与 Headless 配置合并，真实 Headless 客户端连接回环模拟模型 | 60 个技能可读。两个角色分别接收指令并返回，执行者实际加载主技能。重复安装与卸载保留原配置。 |
| Antigravity CLI 1.6.5 | `agy plugin validate --strict --json` 分别检查目录与 ZIP | 60 个技能、2 个角色，零条校验问题。 |
| Qwen Code 0.34.0 | 真实 CLI 连接本机测试服务，发起受控的 `skill` 工具请求 | 请求中包含 60 个技能和两个角色，随后可见主技能正文。 |
| Claude Code 2.1.358 | Stream JSON 初始化响应中的命令与角色清单 | 60 个命令、2 个角色。 |
| Qoder CLI 1.2.6 | `qodercli skills list` 和 `qodercli agents list` | 60 个技能、2 个角色，模型继承。 |
| Codex CLI 0.180.0 | App Server 的 `skills/list` | 60 个技能均启用，扫描错误为 0。另按 TOML 解析角色文件。 |
| Gemini CLI 0.74.1 | `gemini skills list --all` | 60 个技能被发现。 |
| GitHub Copilot CLI 1.0.129 | `copilot skill list --json` | 60 个 pstack 技能，核对个人目录来源。 |
| Pi 1.12.0 | 官方包的 `DefaultResourceLoader` | 60 个技能，无诊断。 |
| Hermes Agent 1.1.1 | `hermes skills list` | 60 个本地技能。 |
| Auggie 1.3.1 | RPC `get_commands` | 60 个技能命令。角色路径依据 Augment CLI v0 文档。 |
| OpenCode 2.6.7 | `opencode debug agents --standalone` | 两个角色均为 `subagent`。 |
| iFlow CLI 0.5.19 | 分别在项目与个人目录运行 `iflow agent list` 与 `iflow agent get` | 两个角色的名称、作用域和正文可读。同名条目可以在两种作用域同时出现，建议只选一种。 |

Kiro CLI 3.14.0 在未登录环境中拒绝 `agent validate`。仅验证 JSON 结构、提示词与技能资源路径。表外平台依据[各宿主文档或兼容索引](platforms.md)进行安装测试。未逐个登录云端产品、上传到技能市场或检验所有模型的回答质量。两个回环测试使用固定回复。

## 浏览器与移动端

- Chromium 与 WebKit 均运行 84 项中英文切换、320 像素窄屏检查、触控搜索、收藏、只读模式、预览、TXT 下载与单文件 HTML 下载。下载逐字节核对。
- 检查 320、390、768、1024、1440 像素等视口和横屏，执行键盘导航与 axe-core 的 WCAG 2.0/2.1 A、AA 自动检测。自动检测不能覆盖全部无障碍要求。
- 测试禁用存储和剪贴板时的手动复制、单文件断网运行、服务工作线程缓存后离线重开。离线回归覆盖首页、选中条目后的刷新和带参数的快捷链接。真实系统剪贴板写入只在隔离的 Chromium CI 环境测试。
- 这些测试使用浏览器引擎与模拟视口。未在 MagicOS、HarmonyOS 2–4 或 HarmonyOS NEXT 实体设备上运行。页面不会注册 YOYO、小艺或系统级技能。

## 从源码复测

在仓库根目录执行。Python 安装测试会实际创建并检查所有支持的项目级和个人级布局，覆盖跨平台共享、链接冲突、局部修改、干跑、重复执行、升级、回滚和卸载。

```sh
python3 -B build.py
python3 -B -m unittest discover -s tests -v
node --test tests/dsh.test.mjs tests/watcher.test.mjs
(cd dist && shasum -a 256 -c SHA256SUMS)
```

构建时可加 `--replay-statechart`，在替换已有产物前回放全部上游样本。若已检出上方固定的上游提交，也可运行 `python3 -B tests/replay_statechart.py /path/to/cursor-plugins/pstack` 单独复核。样本只从上游源码读取，不随安装包分发。

Linux 下用 `sha256sum -c SHA256SUMS`。要验证构建可重复性，请在同一工具链下重复构建，对比两次的校验清单。平台表可用 `python3 -B -m src.platforms > docs/platforms.md` 重新生成。

安装 Node.js 24+、DSH、pnpm 和 agy 后执行 `./verify.sh`。如果 PATH 上有 Qwen Code，还会运行 `python3 -B tests/probe_qwen.py`。网页测试依赖仅用于开发。

```sh
npm install --ignore-scripts --no-save --no-fund --no-audit playwright@1.66.1 axe-core@4.11.0
npx playwright install chromium webkit
node --test tests/browser.test.cjs
ENGINE=webkit node --test tests/browser.test.cjs
```

浏览器测试在本机回环地址启动临时 HTTP 服务。单文件 HTML 不要求运行服务器。当前在线站点部署的是同一次构建生成的 `dist/web/`。发布时应将站点文件与源码分开，保留上一版提交以便回退。
