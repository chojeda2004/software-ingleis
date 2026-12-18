#!/usr/bin/env python3
"""
English Master Academy (A1 -> A2) — Native Windows Desktop App
Inicia un servidor local offline con guardado en %APPDATA% y abre
una ventana nativa real de Windows mediante pywebview (WebView2).
"""

import json
import mimetypes
import os
import socket
import subprocess
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

APP_NAME = "EnglishMasterA1A2"
APP_TITLE = "English Master Academy — A1 a A2"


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


def load_progress() -> dict:
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_progress(payload: dict) -> None:
    tmp = DATA_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(DATA_FILE)


class AppRequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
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
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

        if path == "/api/health":
            self._send_json({"ok": True, "app": APP_NAME, "storage": str(DATA_FILE)})
            return

        if path == "/api/progress":
            self._send_json(load_progress())
            return

        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        target = (APP_DIR / rel).resolve()
        try:
            target.relative_to(APP_DIR.resolve())
        except ValueError:
            self.send_error(403, "Forbidden")
            return

        if not target.is_file():
            self.send_error(404, "Not Found")
            return

        ctype, _ = mimetypes.guess_type(str(target))
        if not ctype:
            ctype = "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
            ctype += "; charset=utf-8"

        data = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/progress":
            try:
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length)
                data = json.loads(raw.decode("utf-8"))
                if not isinstance(data, dict):
                    raise ValueError("Payload must be a JSON object")
                save_progress(data)
                self._send_json({"ok": True})
            except Exception as exc:
                self._send_json({"ok": False, "error": str(exc)}, status=400)
            return

        self.send_error(404, "Unknown endpoint")


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def launch_fallback_app_mode(url: str):
    pf = os.environ.get("PROGRAMFILES", r"C:\Program Files")
    pfx86 = os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")
    local = os.environ.get("LOCALAPPDATA", "")
    candidates = [
        os.path.join(pfx86, r"Microsoft\Edge\Application\msedge.exe"),
        os.path.join(pf, r"Microsoft\Edge\Application\msedge.exe"),
        os.path.join(pf, r"BraveSoftware\Brave-Browser\Application\brave.exe"),
        os.path.join(local, r"BraveSoftware\Brave-Browser\Application\brave.exe"),
        os.path.join(pf, r"Google\Chrome\Application\chrome.exe"),
        os.path.join(pfx86, r"Google\Chrome\Application\chrome.exe"),
        os.path.join(local, r"Google\Chrome\Application\chrome.exe"),
    ]
    browser = next((c for c in candidates if c and os.path.isfile(c)), None)
    if browser:
        prof = Path(local or str(Path.home())) / APP_NAME / "window_profile"
        prof.mkdir(parents=True, exist_ok=True)
        proc = subprocess.Popen([
            browser,
            f"--app={url}",
            f"--user-data-dir={prof}",
            "--window-size=1280,820",
            "--no-first-run",
            "--no-default-browser-check",
        ])
        proc.wait()
    else:
        webbrowser.open(url)


def main():
    mimetypes.init()
    port = find_free_port()
    server = ThreadingHTTPServer(("127.0.0.1", port), AppRequestHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    url = f"http://127.0.0.1:{port}/"
    try:
        import webview

        webview.create_window(
            APP_TITLE,
            url=url,
            width=1280,
            height=820,
            min_size=(960, 640),
            resizable=True,
        )
        webview.start()
    except Exception:
        launch_fallback_app_mode(url)
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
