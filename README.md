# Codex Auto-Commit Hook

This repo-local Codex hook records each `UserPromptSubmit` prompt, then stages and commits the repository when the matching `Stop` event fires.

## What it does

- Enables Codex hooks for this repo in `.codex/config.toml`
- Registers a repo-local hook in `.codex/hooks.json`
- Stores the turn prompt under `.git/codex-hooks/` so it never gets staged
- Acquires a repository lock before running `git add -A` and `git commit`
- Includes the prompt and assistant response in the commit message body
- Creates an empty commit too by default, so every prompt/response turn gets a commit

## Files

- `.codex/config.toml`
- `.codex/hooks.json`
- `.codex/hooks/auto_commit_turn.py`

## Install and use

1. Open the repo in Codex and trust the project so repo-scoped `.codex/` config loads.
2. Make sure the repo has normal git author config (`user.name` and `user.email`).
3. Start working in Codex. On each completed turn, the hook will:
   - persist the prompt on `UserPromptSubmit`
   - take the lock on `Stop`
   - run `git add -A`
   - create one commit whose message contains the prompt and response

## Notes

- The lock prevents two Codex windows from interleaving `git add -A` and `git commit`.
- This does not fully isolate concurrent edits made in the same shared worktree before either turn commits. For true per-window isolation, use separate worktrees.
- Set `CODEX_AUTO_COMMIT_ALLOW_EMPTY=0` if you only want commits when the staged snapshot changed.

## Relevant docs

- [Codex Hooks](https://developers.openai.com/codex/hooks)
