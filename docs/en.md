# pstack adapters

[Open the browser edition](https://felixjiashengfu.github.io/pstack-adapters/) · [Get the release](https://github.com/FelixJiashengFu/pstack-adapters/releases/latest) · [Target IDs and sources](platforms.md) · [中文](../README.md)

Use Lauren Tan's [pstack](https://github.com/cursor/plugins/tree/main/pstack) in a coding assistant or compose a prompt in your browser. The library has 60 skills, 22 playbooks and two role briefs. This is an independent community adaptation.

[![Desktop browser running the bug-fix example](images/desktop.png)](https://felixjiashengfu.github.io/pstack-adapters/#bug-fix)

## On a phone

Open the page, select **EN**, and pick a workflow. Enter a task and copy the preview into your assistant. **Any chat** gives you a standalone request. **With pstack** refers to skills installed on the receiving host. The read-only option adds a request to avoid modifications. It cannot enforce file permissions.

The page builds prompts locally without a model or API key. It saves only the language and bookmark IDs in local storage. All 84 entries have their own examples. The guide shows when the page is available offline and links to a standalone HTML download. On mobile, Back closes the library or guide before changing the selected item. Browser caching and local-file support depend on the device. The mobile UI targets MagicOS, HarmonyOS and HarmonyOS NEXT through the browser. We tested Chromium and WebKit with mobile layouts. Physical phones and native assistant integrations remain unverified.

## Choose a package

| Release asset | Purpose |
| --- | --- |
| `pstack-universal-*.zip` | Offline Python installer with 44 selectable targets, including a generic Agent Skills layout. 21 targets have agent files. The rest include inline briefs. |
| `pstack-skill-*.zip` | One script-free skill with concise bilingual references for all 84 entries. For graphical skill importers, upload the ZIP or select the extracted `pstack/` folder as supported. |
| `pstack-browser-*.html` | Single offline web page. No Python installation. |
| `pstack-web-*.zip` | The complete hosted site with a service worker. Extract together under a single directory on an HTTPS static host. |
| `pstack-dsh-*.zip` | DeepSeek Harness presets and `pstack_delegate`. |
| `pstack-antigravity-*.zip` | Google Antigravity plugin with two agents. |

Compare the download with `SHA256SUMS`. Extract each ZIP into a separate directory. For the universal installer, run the following commands in that directory with Python 3.10+. Replace the project path and choose the IDs you actually use.

```sh
python3 install.py list
python3 install.py install codex claude-code --project "/path/to/project" --dry-run
python3 install.py install codex claude-code --project "/path/to/project"
python3 install.py check codex claude-code --project "/path/to/project"
```

Run `python3 install.py check --project "/path/to/project"` to check all registered targets together. Use `--user` for the default personal layout or add `--skills-only` to skip new agent definitions. Keep the receipt. To remove one client, run `python3 install.py uninstall codex --project "/path/to/project"`. Shared files stay until the last registered target is removed. [Installation and recovery](portable.md).

## Standalone plugins

**Google Antigravity**

```sh
agy plugin validate . --strict --json
agy plugin install "$PWD"
agy agents
```

Select either role or ask the parent to use `invoke_subagent`. Run `agy plugin uninstall pstack-adapters` to remove the plugin.

**DeepSeek Harness**

```sh
python3 install.py install
python3 install.py check
PSTACK_DSH="${DSH_HOME:-$HOME/.dsh}/pstack-adapters"
node "$PSTACK_DSH/dsh.mjs" install headless
```

Use `web` or `headless` as needed. On macOS use `desktop` after initializing and quitting the desktop app, or use its plugin manager to add the installed folder. Remove each binding with `node "$PSTACK_DSH/dsh.mjs" uninstall headless` (substitute the relevant profile), then run `python3 install.py uninstall`.

## First task

> Use pstack-poteto-mode to reproduce a conversion error. Ask poteto-agent to fix only the converter and its tests. Have comment-sicko audit the changed comments read-only. Preserve units and assumptions. Rerun the original case. Report real results and say if delegation was unavailable.

New users can start with `pstack-poteto-help`. See `CATALOG.md` in the full packs. Independent agents, external tools, different models and scheduling require host support and permission. Comment cleanup requires an explicit request.

Run `python3 -B build.py` to build from the pinned upstream Git tree. See [verification](verification.md) for tests, runtime checks and limitations. The [upstream](../LICENSE.pstack) and [adapter](../LICENSE) MIT licenses are included.
