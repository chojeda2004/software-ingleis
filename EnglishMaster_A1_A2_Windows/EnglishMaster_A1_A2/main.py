#!/usr/bin/env python3
"""
English Master Academy — Native Windows desktop launcher.

The interface is hosted inside a native PyWebView window backed by
Microsoft Edge WebView2. It never opens the application in the default browser.
Progress is stored locally in %APPDATA%\EnglishMasterA1A2.
"""

import json
import mimetypes
import os
import socket
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import messagebox
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

APP_NAME = "EnglishMasterA1A2"
APP_TITLE = "English Master Academy — A1 a A2"
WEBVIEW2_CLIENT_ID = "{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
WEBVIEW2_DOWNLOAD_PAGE = "https://developer.microsoft.com/microsoft-edge/webview2/"


def get_app_dir() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / "app"
    return Path(__file__).resolve().parent / "app"


def get_data_dir() -> Path:
    base = os.environ.get("APPDATA") or os.environ.get("LOCALAPPDATA") or str(Path.home())
    data_dir = Path(base) / APP_NAME
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


APP_DIR = get_app_dir()
DATA_FILE = get_data_dir() / "progress.json"


def show_startup_error(message: str) -> None:
    """Show a native Windows message without opening a browser."""
    try:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(APP_TITLE, message, parent=root)
        root.destroy()
    except Exception:
        # Last-resort native Windows message box.
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, message, APP_TITLE, 0x10)
        except Exception:
            pass


def is_webview2_runtime_installed() -> bool:
    """Check both per-user and per-machine Evergreen Runtime registry keys."""
    if sys.platform != "win32":
        return False

    try:
        import winreg
    except ImportError:
        return False

    machine_key = r"SOFTWARE\Microsoft\EdgeUpdate\Clients" + "\\" + WEBVIEW2_CLIENT_ID
    user_key = r"Software\Microsoft\EdgeUpdate\Clients" + "\\" + WEBVIEW2_CLIENT_ID
    locations = [
        (winreg.HKEY_LOCAL_MACHINE, machine_key, winreg.KEY_WOW64_32KEY),
        (winreg.HKEY_LOCAL_MACHINE, machine_key, winreg.KEY_WOW64_64KEY),
        (winreg.HKEY_CURRENT_USER, user_key, 0),
    ]

    for root, key_path, view_flag in locations:
        try:
            access = winreg.KEY_READ | view_flag
            with winreg.OpenKey(root, key_path, 0, access) as key:
                version, _ = winreg.QueryValueEx(key, "pv")
                if version and version != "0.0.0.0":
                    return True
        except OSError:
            continue

    return False


def get_webview2_bootstrapper() -> Path | None:
    """Find the Microsoft Evergreen bootstrapper bundled with the EXE or source."""
    root = Path(sys._MEIPASS) if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS") else Path(__file__).resolve().parent
    candidate = root / "assets" / "MicrosoftEdgeWebview2Setup.exe"
    return candidate if candidate.is_file() else None


def ensure_webview2_runtime() -> bool:
    if is_webview2_runtime_installed():
        return True

    bootstrapper = get_webview2_bootstrapper()
    if bootstrapper:
        try:
            flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            subprocess.run(
                [str(bootstrapper), "/silent", "/install"],
                check=False,
                timeout=600,
                creationflags=flags,
            )
        except (OSError, subprocess.TimeoutExpired):
            pass

    if is_webview2_runtime_installed():
        return True

    show_startup_error(
        "English Master necesita Microsoft Edge WebView2 Runtime para mostrar "
        "la aplicación en una ventana de escritorio.\n\n"
        "No se abrirá Chrome, Edge ni una página web como alternativa.\n\n"
        "Instala el Evergreen WebView2 Runtime desde Microsoft y vuelve a abrir "
        "English Master:\n" + WEBVIEW2_DOWNLOAD_PAGE
    )
    return False


def load_progress() -> dict:
    if DATA_FILE.exists():
        try:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except (OSError, json.JSONDecodeError):
            return {}
    return {}


def save_progress(payload: dict) -> None:
    tmp = DATA_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(DATA_FILE)


class AppRequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Keep the desktop application quiet.
        pass

    def _send_json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = unquote(urlparse(self.path).path)

        if path == "/api/health":
            self._send_json({"ok": True, "app": APP_NAME})
            return

        if path == "/api/progress":
            self._send_json(load_progress())
            return

        relative = "index.html" if path in ("", "/") else path.lstrip("/")
        target = (APP_DIR / relative).resolve()

        try:
            target.relative_to(APP_DIR.resolve())
        except ValueError:
            self.send_error(403, "Forbidden")
            return

        if not target.is_file():
            self.send_error(404, "Not Found")
            return

        content_type, _ = mimetypes.guess_type(str(target))
        if not content_type:
            content_type = "application/octet-stream"
        if content_type.startswith("text/") or content_type in ("application/javascript", "application/json"):
            content_type += "; charset=utf-8"

        data = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        path = urlparse(self.path).path
        if path != "/api/progress":
            self.send_error(404, "Unknown endpoint")
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length)
            payload = json.loads(raw.decode("utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("Progress payload must be a JSON object")
            save_progress(payload)
            self._send_json({"ok": True})
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError, OSError) as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=400)


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def main() -> int:
    if sys.platform != "win32":
        show_startup_error("Esta versión de English Master está preparada para Windows.")
        return 1

    try:
        import webview
    except ImportError:
        show_startup_error(
            "Falta PyWebView. Vuelve a instalar English Master desde el instalador "
            "oficial o ejecuta: python -m pip install -r requirements.txt"
        )
        return 1

    if not ensure_webview2_runtime():
        return 1

    mimetypes.init()
    port = find_free_port()
    server = ThreadingHTTPServer(("127.0.0.1", port), AppRequestHandler)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    app_url = f"http://127.0.0.1:{port}/"
    try:
        webview.create_window(
            APP_TITLE,
            url=app_url,
            width=1280,
            height=820,
            min_size=(960, 640),
            resizable=True,
            text_select=True,
            zoomable=True,
        )
        # Force Microsoft's embedded WebView2 engine, not a system browser.
        webview.start(gui="edgechromium", debug=False)
    except Exception as exc:
        show_startup_error(
            "No se pudo iniciar la ventana nativa de English Master.\n\n"
            f"Detalle: {exc}\n\n"
            "Comprueba que Microsoft Edge WebView2 Runtime esté instalado."
        )
        return 1
    finally:
        server.shutdown()
        server.server_close()
        server_thread.join(timeout=2)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
