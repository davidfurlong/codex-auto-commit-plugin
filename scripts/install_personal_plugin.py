#!/usr/bin/env python3

import json
import os
import pathlib
import shutil


REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
PLUGIN_NAME = "auto-commit"
SOURCE_PLUGIN_DIR = REPO_ROOT / "plugins" / PLUGIN_NAME
TARGET_PLUGIN_DIR = pathlib.Path.home() / ".codex" / "plugins" / PLUGIN_NAME
MARKETPLACE_PATH = pathlib.Path.home() / ".agents" / "plugins" / "marketplace.json"


def load_json(path: pathlib.Path) -> dict:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_json(path: pathlib.Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def ensure_marketplace_entry() -> None:
    marketplace = load_json(MARKETPLACE_PATH)
    marketplace.setdefault("name", "personal-plugins")
    marketplace.setdefault("interface", {"displayName": "Personal Plugins"})
    plugins = marketplace.setdefault("plugins", [])

    entry = {
        "name": PLUGIN_NAME,
        "source": {
            "source": "local",
            "path": "./.codex/plugins/auto-commit",
        },
        "policy": {
            "installation": "AVAILABLE",
            "authentication": "ON_INSTALL",
        },
        "category": "Productivity",
    }

    replaced = False
    for index, plugin in enumerate(plugins):
        if plugin.get("name") == PLUGIN_NAME:
            plugins[index] = entry
            replaced = True
            break

    if not replaced:
        plugins.append(entry)

    write_json(MARKETPLACE_PATH, marketplace)


def main() -> int:
    if not SOURCE_PLUGIN_DIR.exists():
        raise SystemExit(f"Plugin source not found: {SOURCE_PLUGIN_DIR}")

    TARGET_PLUGIN_DIR.parent.mkdir(parents=True, exist_ok=True)
    if TARGET_PLUGIN_DIR.exists():
        shutil.rmtree(TARGET_PLUGIN_DIR)
    shutil.copytree(SOURCE_PLUGIN_DIR, TARGET_PLUGIN_DIR)

    ensure_marketplace_entry()

    print(f"Installed plugin to {TARGET_PLUGIN_DIR}")
    print(f"Updated marketplace at {MARKETPLACE_PATH}")
    print("Restart Codex, then enable the Auto Commit plugin from the plugin directory.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
