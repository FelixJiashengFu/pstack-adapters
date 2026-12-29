# 在 Google Antigravity 使用 pstack

应用、CLI 和 IDE 使用同一个用户插件目录时，只需安装一次。下面以 macOS 上的 agy 1.6.5 为例。应用内已有会话可能还在使用旧的工具列表，请新建会话再试。

## 安装和检查

从仓库构建后，进入仓库根目录运行下列命令。使用发布包时，把解压得到的含有 `plugin.json` 的目录作为 `dist/antigravity`。

```sh
agy plugin validate ./dist/antigravity --strict --json
agy plugin install ./dist/antigravity
agy plugin list --json
agy agents
```

在验证结果中检查 `components.skills` 为 60，`components.agents` 为 2。再确认插件 `pstack-adapters` 已启用，两个名称均出现在 `agy agents` 中。若手动停用过，执行 `agy plugin enable pstack-adapters`。

## 用法

在会话中输入「用 pstack-poteto-mode 处理这个回归，先复现，再修复，只允许改动指定的两个文件」。也可以直接点名角色。

- `poteto-agent` 读取主流程和相关工程原则，完成指定任务，并返回验证证据。
- `comment-sicko` 默认只读。明确要求清理时，只允许删除多余注释，保留公式、单位、校准假设和具有语义的指令。

两个角色都能作为主代理或由父代理通过 `invoke_subagent` 调用。模型使用 `inherit`。宿主的权限和工具可用性仍然适用。要确认实际委派，检查会话中是否出现对应名称的子任务及最终回执。

```sh
agy --agent comment-sicko --mode plan -p '只读审查当前项目的注释，列出依据，不要编辑文件。'
```

这条命令会向已配置的模型发起请求，按你的账户方案计费。安装和静态校验无需发送项目代码。

## 停用和卸载

```sh
agy plugin disable pstack-adapters
agy plugin uninstall pstack-adapters
```

如果所在项目另外声明了同名角色，请先核对项目设置。不要删除其他来源的角色文件。

参考 Google 的[插件开发指南](https://antigravity.google/docs/build-plugins/)和[自定义子代理规范](https://antigravity.google/docs/subagents/)。
