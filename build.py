"""Build CompetitionMonitor desktop executable with PyInstaller."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST_DIR = ROOT / "dist"
SPEC_FILE = ROOT / "CompetitionMonitor.spec"
EXE_NAME = "CompetitionMonitor"


def _separator() -> str:
    return ";" if sys.platform == "win32" else ":"


def build() -> Path:
    try:
        import PyInstaller  # noqa: F401
    except ImportError as exc:
        raise SystemExit("PyInstaller not found. Run: pip install -r requirements-desktop.txt") from exc

    if SPEC_FILE.exists():
        SPEC_FILE.unlink()

    sep = _separator()
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--name",
        EXE_NAME,
        "--onefile",
        "--windowed",
        "--add-data",
        f"static{sep}static",
        "--add-data",
        f".env.example{sep}.",
        "--collect-all",
        "PyQt6",
        "--hidden-import",
        "uvicorn.logging",
        "--hidden-import",
        "uvicorn.loops.auto",
        "--hidden-import",
        "uvicorn.protocols.http.auto",
        "--hidden-import",
        "uvicorn.lifespan.on",
        "--hidden-import",
        "multipart",
        "--hidden-import",
        "pydantic_settings",
        "--hidden-import",
        "openai",
        "--hidden-import",
        "httpx",
        "--hidden-import",
        "bs4",
        "--hidden-import",
        "selenium",
        "--collect-submodules",
        "uvicorn",
        "--collect-submodules",
        "app",
        str(ROOT / "desktop_app.py"),
    ]

    print("Running:", " ".join(cmd))
    subprocess.run(cmd, cwd=ROOT, check=True)

    exe_suffix = ".exe" if sys.platform == "win32" else ""
    exe_path = DIST_DIR / f"{EXE_NAME}{exe_suffix}"
    if not exe_path.exists():
        raise SystemExit(f"Build finished but executable not found: {exe_path}")

    print(f"\nBuild complete: {exe_path}")
    print(f"Config on first run: %APPDATA%\\CompetitorMonitor\\.env")
    return exe_path


if __name__ == "__main__":
    build()
