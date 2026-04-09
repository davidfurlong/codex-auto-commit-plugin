# Auto Commit Plugin

This Codex plugin installs global `UserPromptSubmit` and `Stop` hooks that commit each Codex turn into git with an atomic repository lock.

> [!WARNING]
> Prompts and agent responses may be committed verbatim into git history. Do not paste API keys, passwords, tokens, private keys, or other secrets into Codex while this plugin is enabled.

## What it does

- Records the prompt under `.git/codex-hooks/turn-prompts/`
- Takes a repository lock under `.git/codex-hooks/auto-commit.lock`
- Runs `git add -A`
- Creates one commit with the prompt and response in the commit message body
- Silently skips directories that are not inside git repositories

## Notes

- This plugin is global once enabled in Codex.
- The hook prevents `git add -A` and `git commit` from interleaving across Codex windows in the same repo.
- It does not fully isolate concurrent edits in a shared worktree before commit time. Use separate worktrees for strict isolation.
- Set `CODEX_AUTO_COMMIT_ALLOW_EMPTY=0` to skip empty per-turn commits.
