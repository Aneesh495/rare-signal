"""Threaded HTTP server exposing the Rare Signal JSON API and built web assets."""

from __future__ import annotations

from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from rare_signal.api.routes import AppRuntime, dispatch_api_request


class RareSignalHTTPServer(ThreadingHTTPServer):
    """ThreadingHTTPServer bound to AppRuntime and static dist directory."""

    allow_reuse_address = True

    def __init__(
        self,
        server_address: tuple[str, int],
        runtime: AppRuntime,
        static_dir: Path,
    ) -> None:
        self.runtime = runtime
        self.static_dir = static_dir
        super().__init__(server_address, RareSignalRequestHandler)


class RareSignalRequestHandler(BaseHTTPRequestHandler):
    """Serves API endpoints and static files with bounded request sizes."""

    server: RareSignalHTTPServer  # type: ignore[assignment]

    def log_message(self, format: str, *args: object) -> None:
        # Suppress noisy stdout access logs during automated runs
        return

    def _send_json(self, status: int, payload: dict[str, object]) -> None:
        raw = json.dumps(payload, sort_keys=True).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _serve_static(self, req_path: str) -> None:
        rel = "index.html" if req_path in ("/", "") else req_path.lstrip("/")
        candidate = (self.server.static_dir / rel).resolve()
        root_resolved = self.server.static_dir.resolve()
        if not str(candidate).startswith(str(root_resolved)) or not candidate.is_file():
            candidate = root_resolved / "index.html"
        if not candidate.is_file():
            self._send_json(404, {"error": "Static UI bundle not built; run make build"})
            return
        mime, _ = mimetypes.guess_type(str(candidate))
        content = candidate.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", mime or "application/octet-stream")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/"):
            status, payload = dispatch_api_request(
                self.server.runtime,
                "GET",
                parsed.path,
                parse_qs(parsed.query),
                None,
            )
            self._send_json(status, payload)
            return
        self._serve_static(parsed.path)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if not parsed.path.startswith("/api/"):
            self._send_json(404, {"error": "POST only supported on /api/*"})
            return
        length = int(self.headers.get("Content-Length", "0"))
        max_bytes = self.server.runtime.config.budget.http_max_body_bytes
        if length > max_bytes:
            self._send_json(413, {"error": f"Request body exceeds {max_bytes} bytes limit"})
            return
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            body = json.loads(raw.decode("utf-8")) if raw else {}
        except json.JSONDecodeError as exc:
            self._send_json(400, {"error": f"Invalid JSON body: {exc}"})
            return
        status, payload = dispatch_api_request(
            self.server.runtime,
            "POST",
            parsed.path,
            parse_qs(parsed.query),
            body if isinstance(body, dict) else {},
        )
        self._send_json(status, payload)


def start_server(
    runtime: AppRuntime,
    *,
    host: str = "127.0.0.1",
    port: int = 8421,
) -> RareSignalHTTPServer:
    """Create and bind the Rare Signal HTTP server."""
    static_dir = runtime.config.repo_root / "web" / "dist"
    return RareSignalHTTPServer((host, port), runtime, static_dir)
