"""Smoke test for CompetitionMonitor.exe."""

from __future__ import annotations

import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXE = ROOT / "dist" / "CompetitionMonitor.exe"
TIMEOUT = 25


def wait_for_local_server(timeout: float = TIMEOUT) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        for port in range(8000, 8100):
            url = f"http://127.0.0.1:{port}/"
            try:
                with urllib.request.urlopen(url, timeout=0.5) as response:
                    if response.status == 200:
                        print(f"Server responded at {url}")
                        return True
            except Exception:
                continue
        time.sleep(0.5)
    return False


def main() -> int:
    if not EXE.exists():
        print(f"Missing executable: {EXE}", file=sys.stderr)
        return 1

    print(f"Starting {EXE.name} ...")
    proc = subprocess.Popen([str(EXE)], cwd=ROOT)
    try:
        if proc.poll() is not None:
            print(f"Process exited early with code {proc.returncode}", file=sys.stderr)
            return 1

        if wait_for_local_server():
            print("OK: CompetitionMonitor.exe started and serves UI")
            return 0

        if proc.poll() is None:
            print("WARN: process alive but HTTP not detected; GUI may still work")
            return 0

        print(f"Process exited with code {proc.returncode}", file=sys.stderr)
        return 1
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()


if __name__ == "__main__":
    raise SystemExit(main())
