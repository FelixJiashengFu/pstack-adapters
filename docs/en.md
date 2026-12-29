# pstack for DeepSeek Harness and Google Antigravity

Independent ports of [Lauren Tan's pstack](https://github.com/cursor/plugins/tree/main/pstack). Each pack includes 60 namespaced skills, 22 playbooks and two roles that inherit the host model.

Download the desired ZIP from [Releases](https://github.com/FelixJiashengFu/pstack-adapters/releases/latest). Unzip it into an empty folder and run the following commands there.

## Google Antigravity

```sh
agy plugin validate . --strict --json
agy plugin install "$PWD"
agy agents
```

Select either role or ask the parent to use `invoke_subagent`. Run `agy plugin uninstall pstack-adapters` to remove this plugin.

## DeepSeek Harness

```sh
python3 install.py install
python3 install.py check
PSTACK_DSH="${DSH_HOME:-$HOME/.dsh}/pstack-adapters"
node "$PSTACK_DSH/dsh.mjs" install headless
```

Choose `web` or `headless` for each profile you use. On macOS use `desktop` after initializing and quitting the desktop app, or use the app's plugin manager to add the installed folder. Remove each binding with `node "$PSTACK_DSH/dsh.mjs" uninstall headless` (substitute the relevant profile), then run `python3 install.py uninstall`.

## Try it

Ask the host to use `pstack-poteto-mode` to reproduce a failure with `poteto-agent`, have `comment-sicko` audit only the comments in the affected files, and rerun the failing check. DSH delegates with `pstack_delegate`. A fallback without delegation should be explicitly labeled. For the full list see CATALOG.md in either package.

Comment cleanup requires an explicit request. The role preserves scientific units, assumptions, citations, license notices and executable directives. Host permissions still apply. External tools, different model families, automatic scheduling and cloud workspaces depend on the host.

Run `python3 -B build.py` to build the pinned upstream Git tree. With both CLIs installed, run `./verify.sh` to check the packaged artifacts. DSH integration tests run real child sessions against a local deterministic model fixture. Upstream and adapter licenses are included in each archive.
