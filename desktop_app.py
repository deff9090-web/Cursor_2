"""Desktop entry point: local FastAPI server + native window."""

from __future__ import annotations

import socket
import sys
import threading
import time
import urllib.error
import urllib.request

from app.runtime import setup_desktop_environment

setup_desktop_environment()

import uvicorn
import webview

from app.main import app

APP_TITLE = "Мониторинг конкурентов"
HOST = "127.0.0.1"


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((HOST, 0))
        return sock.getsockname()[1]


def wait_for_server(url: str, timeout: float = 20.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1) as response:
                if response.status == 200:
                    return
        except (urllib.error.URLError, TimeoutError, OSError):
            time.sleep(0.15)
    raise RuntimeError("Не удалось запустить локальный сервер приложения")


def run_server(port: int) -> None:
    config = uvicorn.Config(app, host=HOST, port=port, log_level="warning")
    server = uvicorn.Server(config)
    server.run()


def main() -> None:
    port = find_free_port()
    url = f"http://{HOST}:{port}/"

    thread = threading.Thread(target=run_server, args=(port,), daemon=True)
    thread.start()
    wait_for_server(url)

    webview.create_window(
        APP_TITLE,
        url,
        width=1280,
        height=860,
        min_size=(900, 600),
    )
    webview.start(gui="edgechromium")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback

        traceback.print_exc()
        input("\nНажмите Enter для выхода...")
        sys.exit(1)
