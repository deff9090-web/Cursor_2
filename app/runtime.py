"""Paths and environment setup for dev server and frozen desktop builds."""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

APP_NAME = "CompetitorMonitor"


def is_frozen() -> bool:
    return getattr(sys, "frozen", False)


def bundle_dir() -> Path:
    if is_frozen():
        return Path(getattr(sys, "_MEIPASS"))
    return Path(__file__).resolve().parent.parent


def app_data_dir() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home()))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path.home() / ".local" / "share"

    path = base / APP_NAME
    path.mkdir(parents=True, exist_ok=True)
    return path


def static_dir() -> Path:
    return bundle_dir() / "static"


def env_file_path() -> Path:
    if is_frozen():
        return app_data_dir() / ".env"
    return bundle_dir() / ".env"


def history_file_path() -> Path:
    if is_frozen():
        return app_data_dir() / "history.json"
    return bundle_dir() / "history.json"


def ensure_env_file() -> Path:
    env_path = env_file_path()
    if env_path.exists():
        return env_path

    example = bundle_dir() / ".env.example"
    if example.exists():
        shutil.copyfile(example, env_path)
    else:
        env_path.write_text(
            "\n".join(
                [
                    "OPENAI_API_KEY=",
                    "OPENAI_MODEL=gpt-4o-mini",
                    "OPENAI_VISION_MODEL=gpt-4o-mini",
                    "HISTORY_MAX_ENTRIES=10",
                ]
            )
            + "\n",
            encoding="utf-8",
        )
    return env_path


def setup_desktop_environment() -> None:
    if not is_frozen():
        return

    ensure_env_file()
    os.environ.setdefault("HISTORY_FILE", str(history_file_path()))
