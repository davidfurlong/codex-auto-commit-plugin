# Codex Auto Commit Plugin

Each prompt and agent response is committed automatically alongside the agent's file changes, so the context of the change is not lost. Instead of reverting an agent change, prompt it to fix the next commit instead. See [this post from Peter Steinberger](https://x.com/steipete/status/1978374509779431435?s=20).

> [!WARNING]
> Prompts and agent responses may be committed verbatim into git history. Do not paste API keys, passwords, tokens, private keys, or other secrets into Codex while this plugin is enabled.

## Install

### Personal install

```bash
git clone https://github.com/davidfurlong/codex-auto-commit-plugin.git
cd codex-auto-commit-plugin
python3 scripts/install_personal_plugin.py
```

If Codex is already running, restart it. Then:

1. Select `Plugins` from the left sidebar.

   ![Plugins in the left sidebar](docs/images/install-step-1-plugins-sidebar.png)

2. Open the marketplace dropdown that defaults to `Built by OpenAI`, then select `Personal Plugins`.

   ![Selecting Personal Plugins from the marketplace dropdown](docs/images/install-step-2-personal-plugins.png)

3. Find `Auto Commit` and press the `+` button.

   ![Installing the Auto Commit plugin](docs/images/install-step-3-auto-commit.png)

### Repo-scoped install

1. Clone this repo locally.
2. Open the repo in Codex.
3. If Codex is already running, restart it.
4. Select `Plugins` from the left sidebar.
5. Open the marketplace dropdown that defaults to `Built by OpenAI`, then select `Hook Git Local`.
6. Find `Auto Commit` and press the `+` button.

## Docs

- [Codex Hooks](https://developers.openai.com/codex/hooks)
- [Build plugins](https://developers.openai.com/codex/plugins/build)
