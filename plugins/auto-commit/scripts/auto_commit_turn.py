#!/usr/bin/env python3

import fcntl
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
from typing import Any


ALLOW_EMPTY_COMMITS = os.environ.get("CODEX_AUTO_COMMIT_ALLOW_EMPTY", "1") != "0"
MAX_SUBJECT_LENGTH = 72


class HookError(RuntimeError):
    """Raised when the hook cannot safely complete its job."""


def git_output(cwd: str, *args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def git_run(cwd: str, *args: str) -> None:
    subprocess.run(
        ["git", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    )


def safe_name(value: str) -> str:
    sanitized = re.sub(r"[^A-Za-z0-9._-]+", "_", value)
    return sanitized or "unknown"


def ensure_git_repo(cwd: str) -> tuple[pathlib.Path, pathlib.Path]:
    try:
        git_root = pathlib.Path(git_output(cwd, "rev-parse", "--show-toplevel"))
        git_dir = pathlib.Path(git_output(cwd, "rev-parse", "--git-dir"))
    except subprocess.CalledProcessError as exc:
        raise HookError("Current working directory is not inside a git repository.") from exc

    if not git_dir.is_absolute():
        git_dir = git_root / git_dir

    return git_root, git_dir


def write_json_atomic(path: pathlib.Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=path.parent,
        delete=False,
    ) as tmp:
        json.dump(payload, tmp, ensure_ascii=False, indent=2)
        tmp.write("\n")
        temp_name = tmp.name
    os.replace(temp_name, path)


def load_prompt_state(path: pathlib.Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def first_nonempty_line(text: str, fallback: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped:
            return stripped
    return fallback


def build_commit_message(
    *,
    prompt: str,
    response: str,
    session_id: str,
    turn_id: str,
    model: str,
) -> str:
    subject_seed = first_nonempty_line(prompt, f"turn {turn_id}")
    subject = f"codex: {subject_seed}"
    if len(subject) > MAX_SUBJECT_LENGTH:
        subject = subject[: MAX_SUBJECT_LENGTH - 3].rstrip() + "..."

    sections = [
        subject,
        "",
        f"session_id: {session_id}",
        f"turn_id: {turn_id}",
        f"model: {model}",
        "",
        "Prompt:",
        prompt or "(empty prompt)",
        "",
        "Response:",
        response or "(empty response)",
    ]
    return "\n".join(sections) + "\n"


def emit(result: dict[str, Any]) -> int:
    json.dump(result, sys.stdout, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


def record_prompt(payload: dict[str, Any], git_dir: pathlib.Path) -> int:
    session_id = safe_name(payload["session_id"])
    turn_id = safe_name(payload["turn_id"])
    prompt_path = git_dir / "codex-hooks" / "turn-prompts" / session_id / f"{turn_id}.json"
    write_json_atomic(
        prompt_path,
        {
            "session_id": payload["session_id"],
            "turn_id": payload["turn_id"],
            "prompt": payload.get("prompt", ""),
        },
    )
    return emit({"continue": True})


def commit_turn(payload: dict[str, Any], git_root: pathlib.Path, git_dir: pathlib.Path) -> int:
    session_id = safe_name(payload["session_id"])
    turn_id = safe_name(payload["turn_id"])
    prompt_path = git_dir / "codex-hooks" / "turn-prompts" / session_id / f"{turn_id}.json"
    if payload.get("stop_hook_active") and not prompt_path.exists():
        return emit({"continue": True})

    state = load_prompt_state(prompt_path)
    prompt = state.get("prompt", "")
    response = payload.get("last_assistant_message") or ""

    lock_path = git_dir / "codex-hooks" / "auto-commit.lock"
    lock_path.parent.mkdir(parents=True, exist_ok=True)

    with lock_path.open("w", encoding="utf-8") as lock_file:
        fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)

        git_run(str(git_root), "add", "-A")

        commit_args = ["commit", "--cleanup=verbatim"]
        if ALLOW_EMPTY_COMMITS:
            commit_args.append("--allow-empty")

        commit_message = build_commit_message(
            prompt=prompt,
            response=response,
            session_id=payload["session_id"],
            turn_id=payload["turn_id"],
            model=payload.get("model", "unknown"),
        )

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=git_dir,
            delete=False,
        ) as message_file:
            message_file.write(commit_message)
            message_path = message_file.name

        committed = False
        try:
            if not ALLOW_EMPTY_COMMITS:
                diff_result = subprocess.run(
                    ["git", "diff", "--cached", "--quiet"],
                    cwd=git_root,
                    capture_output=True,
                    text=True,
                )
                if diff_result.returncode == 0:
                    committed = True
                    return emit({"continue": True})
                if diff_result.returncode not in (0, 1):
                    raise HookError(diff_result.stderr.strip() or "Unable to inspect staged diff.")

            git_run(str(git_root), *commit_args, "-F", message_path)
            committed = True
        finally:
            os.unlink(message_path)
            if committed and prompt_path.exists():
                prompt_path.unlink()

    return emit({"continue": True})


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        event = payload.get("hook_event_name")
        if event not in {"UserPromptSubmit", "Stop"}:
            return emit({"continue": True})

        try:
            git_root, git_dir = ensure_git_repo(payload["cwd"])
        except HookError:
            return emit({"continue": True})

        if event == "UserPromptSubmit":
            return record_prompt(payload, git_dir)

        return commit_turn(payload, git_root, git_dir)
    except HookError as exc:
        return emit({"continue": True, "systemMessage": f"auto-commit hook: {exc}"})
    except subprocess.CalledProcessError as exc:
        stderr = (exc.stderr or "").strip()
        message = stderr or str(exc)
        return emit({"continue": True, "systemMessage": f"auto-commit hook: {message}"})
    except Exception as exc:  # pragma: no cover - defensive guard for hook stability
        return emit({"continue": True, "systemMessage": f"auto-commit hook crashed: {exc}"})


if __name__ == "__main__":
    raise SystemExit(main())
