#!/usr/bin/env python3
"""Servidor local leve para o PWA Plano AI Engineer 2027 com sync JSON via Tailscale."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import threading
import urllib.error
import urllib.request
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "dados_progresso.json"
MAX_BODY_BYTES = 2 * 1024 * 1024  # 2 MiB
DATA_LOCK = threading.Lock()

BLOCKED_NAMES = {
    "dados_progresso.json",
    "dados_progresso.json.tmp",
    "server.py",
}
BLOCKED_SUFFIXES = {".bat", ".vbs", ".py", ".pyc", ".tmp"}
NO_CACHE_SUFFIXES = {".html", ".js", ".webmanifest"}


def read_stored_data() -> tuple[bool, int, dict | None]:
    """Lê (exists, updatedAt, state) do disco sob lock."""
    with DATA_LOCK:
        if not DATA_FILE.exists():
            return False, 0, None
        try:
            raw = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return False, 0, None
        if not isinstance(raw, dict):
            return False, 0, None
        updated_at = raw.get("updatedAt", 0)
        state = raw.get("state")
        if not isinstance(updated_at, (int, float)) or not isinstance(state, dict):
            return False, 0, None
        return True, int(updated_at), state


def write_stored_data(updated_at: int, state: dict) -> None:
    """Grava JSON de forma atômica no disco."""
    payload = {"updatedAt": int(updated_at), "state": state}
    tmp_file = DATA_FILE.with_suffix(".json.tmp")
    text = json.dumps(payload, ensure_ascii=False, indent=2)
    with DATA_LOCK:
        tmp_file.write_text(text, encoding="utf-8")
        os.replace(tmp_file, DATA_FILE)


class PwaSyncHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def log_message(self, format: str, *args) -> None:
        print(f"[PWA] {self.address_string()} - {format % args}", flush=True)

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _is_blocked_path(self, raw_path: str) -> bool:
        decoded = unquote(raw_path)
        parts = [p for p in decoded.replace("\\", "/").split("/") if p]
        for part in parts:
            if part.startswith("."):
                return True
        if parts:
            leaf = parts[-1].lower()
            if leaf in BLOCKED_NAMES:
                return True
            if Path(leaf).suffix.lower() in BLOCKED_SUFFIXES:
                return True
        return False

    def end_headers(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        if not path.startswith("/api/"):
            suffix = Path(path).suffix.lower()
            if path == "/" or suffix in NO_CACHE_SUFFIXES:
                self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/health":
            self._send_json(200, {"ok": True, "app": "plano-ai-engineer-2027"})
            return

        if path == "/api/state":
            exists, updated_at, state = read_stored_data()
            self._send_json(
                200,
                {"exists": exists, "updatedAt": updated_at, "state": state},
            )
            return

        if path.startswith("/api/"):
            self._send_json(404, {"error": "not_found"})
            return

        if self._is_blocked_path(path):
            self.send_error(404, "File not found")
            return

        super().do_GET()

    def do_HEAD(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/") or self._is_blocked_path(parsed.path):
            self.send_error(404, "File not found")
            return
        super().do_HEAD()

    def _handle_state_write(self) -> None:
        content_len_raw = self.headers.get("Content-Length")
        if content_len_raw is None:
            self._send_json(400, {"error": "missing_content_length"})
            return
        try:
            content_len = int(content_len_raw)
        except ValueError:
            self._send_json(400, {"error": "invalid_content_length"})
            return
        if content_len < 0 or content_len > MAX_BODY_BYTES:
            self._send_json(413, {"error": "payload_too_large"})
            return

        raw_body = self.rfile.read(content_len)
        try:
            data = json.loads(raw_body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json(400, {"error": "invalid_json"})
            return

        if not isinstance(data, dict):
            self._send_json(400, {"error": "expected_object"})
            return

        client_updated_at = data.get("updatedAt")
        client_state = data.get("state")
        force = bool(data.get("force", False))

        if (
            not isinstance(client_updated_at, (int, float))
            or isinstance(client_updated_at, bool)
            or not isinstance(client_state, dict)
        ):
            self._send_json(400, {"error": "invalid_payload"})
            return

        client_ts = int(client_updated_at)
        with DATA_LOCK:
            server_exists = False
            server_ts = 0
            server_state: dict | None = None
            if DATA_FILE.exists():
                try:
                    existing = json.loads(DATA_FILE.read_text(encoding="utf-8"))
                    if (
                        isinstance(existing, dict)
                        and isinstance(existing.get("updatedAt"), (int, float))
                        and isinstance(existing.get("state"), dict)
                    ):
                        server_exists = True
                        server_ts = int(existing["updatedAt"])
                        server_state = existing["state"]
                except (OSError, json.JSONDecodeError):
                    server_exists = False

            if server_exists and server_ts > client_ts and not force:
                conflict = True
            else:
                conflict = False
                payload = {"updatedAt": client_ts, "state": client_state}
                tmp_file = DATA_FILE.with_suffix(".json.tmp")
                tmp_file.write_text(
                    json.dumps(payload, ensure_ascii=False, indent=2),
                    encoding="utf-8",
                )
                os.replace(tmp_file, DATA_FILE)

        if conflict:
            self._send_json(
                409,
                {
                    "conflict": True,
                    "updatedAt": server_ts,
                    "state": server_state,
                },
            )
            return

        self._send_json(200, {"ok": True, "updatedAt": client_ts})

    def do_PUT(self) -> None:
        if urlparse(self.path).path == "/api/state":
            self._handle_state_write()
            return
        self._send_json(404, {"error": "not_found"})

    def do_POST(self) -> None:
        if urlparse(self.path).path == "/api/state":
            self._handle_state_write()
            return
        self._send_json(404, {"error": "not_found"})


def is_server_running(host: str, port: int) -> bool:
    """Retorna True se /api/health ja responde HTTP 200 neste host:porta."""
    url = f"http://{host}:{port}/api/health"
    try:
        with urllib.request.urlopen(url, timeout=1.0) as resp:
            return resp.status == 200
    except (OSError, urllib.error.URLError):
        return False


def resolve_open_url(host: str, port: int) -> str:
    """Retorna a URL HTTPS do Tailscale Serve se ativa para a porta, senao local."""
    local_url = f"http://{host}:{port}/"
    try:
        proc = subprocess.run(
            ["tailscale", "serve", "status"],
            capture_output=True,
            text=True,
            timeout=2.0,
            check=False,
        )
        out = proc.stdout or ""
        if f":{port}" in out:
            match = re.search(r"(https://[A-Za-z0-9.\-]+\.ts\.net)", out)
            if match:
                return match.group(1).rstrip("/") + "/"
    except (OSError, subprocess.SubprocessError):
        pass
    return local_url


def main() -> None:
    parser = argparse.ArgumentParser(description="Servidor PWA + Sync (Tailscale)")
    parser.add_argument("--host", default="127.0.0.1", help="Endereco de escuta")
    parser.add_argument("--port", type=int, default=18765, help="Porta HTTP")
    parser.add_argument(
        "--open",
        action="store_true",
        help="Abre o navegador automaticamente na URL Tailscale ou local",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Sai silenciosamente com codigo 0 se o servidor ja estiver rodando",
    )
    args = parser.parse_args()

    local_url = f"http://{args.host}:{args.port}/"
    open_url = resolve_open_url(args.host, args.port)

    if is_server_running(args.host, args.port):
        if args.open:
            print(f"[PWA] Servidor ja esta rodando. Abrindo {open_url} ...", flush=True)
            webbrowser.open(open_url)
        elif not args.quiet:
            print(f"[PWA] Servidor ja esta rodando em {local_url}", flush=True)
        return

    server = ThreadingHTTPServer((args.host, args.port), PwaSyncHandler)
    print("=" * 64, flush=True)
    print(" Plano de Formacao 2027 - AI Engineer (PWA + Sync Tailscale)", flush=True)
    print("=" * 64, flush=True)
    print(f" Local:     {local_url}", flush=True)
    if open_url != local_url:
        print(f" Tailscale: {open_url}", flush=True)
    print(f" Pasta:     {BASE_DIR}", flush=True)
    print("", flush=True)
    print(" Mantenha esta janela aberta enquanto sincronizar com o celular.", flush=True)
    print(" Pressione Ctrl+C para encerrar o servidor.", flush=True)
    print("=" * 64, flush=True)
    print("", flush=True)

    if args.open:
        timer = threading.Timer(0.5, webbrowser.open, args=(open_url,))
        timer.daemon = True
        timer.start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[PWA] Encerrando servidor...", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
