# Codex Auto Commit Plugin

Each prompt and agent response is committed automatically alongside the agent's file changes, so the context of the change is not lost. Instead of reverting an agent change, prompt it to fix the next commit instead. See [this post from Peter Steinberger](https://x.com/steipete/status/1978374509779431435?s=20).

## Install

### Personal install

```bash
git clone https://github.com/davidfurlong/codex-auto-commit-plugin.git
cd codex-auto-commit-plugin
python3 scripts/install_personal_plugin.py
```

Then:

1. Restart Codex.
2. Open the plugin directory.
3. Choose the `Personal Plugins` marketplace.
4. Install or enable `Auto Commit`.

### Repo-scoped install

1. Clone this repo locally.
2. Open the repo in Codex.
3. Restart Codex.
4. Open the plugin directory.
5. Choose the `Hook Git Local` marketplace.
6. Install or enable `Auto Commit`.

## Docs

- [Codex Hooks](https://developers.openai.com/codex/hooks)
- [Build plugins](https://developers.openai.com/codex/plugins/build)
