---
name: auto-commit-help
description: "Explain how the Auto Commit Codex plugin works, how it is scoped, and how to troubleshoot skipped or duplicate commits."
---

Use this skill when the user asks about the Auto Commit plugin's behavior, installation, scoping, or troubleshooting.

Key facts:

- The plugin installs global Codex hooks through `hooks.json`.
- It records prompt state on `UserPromptSubmit` and commits on `Stop`.
- It silently skips directories that are not inside git repositories.
- It stores transient prompt state under `.git/codex-hooks/` so that state never gets staged.
- It uses a repository lock file to avoid interleaving `git add -A` and `git commit` across Codex windows.
- It can still mix unrelated edits from two windows that are working in the same shared worktree before either turn finishes; separate worktrees are the real isolation boundary.
- `CODEX_AUTO_COMMIT_ALLOW_EMPTY=0` disables empty per-turn commits.

When answering questions about installation or sharing, prefer the plugin README in the repository root first.
