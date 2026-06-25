"""HTTP exporter for scheduler observer stats."""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

from vllm.logger import init_logger

logger = init_logger(__name__)

DEFAULT_PORT = 9090


class StatusExporter:
    """Thread-safe cache + background HTTP server for GET /status."""

    def __init__(self, port: int = DEFAULT_PORT):
        self._port = port
        self._lock = threading.Lock()
        self._cache: dict[str, Any] = {
            "num_waiting": 0,
            "num_running": 0,
        }
        self._server: HTTPServer | None = None
        self._thread: threading.Thread | None = None

    def update(self, stats: dict) -> None:
        with self._lock:
            self._cache.update(stats)

    def snapshot(self) -> dict:
        with self._lock:
            return dict(self._cache)

    def start(self) -> None:
        if self._thread is not None:
            return

        exporter = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                if self.path != "/status":
                    self.send_error(404)
                    return
                body = json.dumps(exporter.snapshot()).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: Any) -> None:
                logger.debug("observer HTTP: " + format, *args)

        self._server = HTTPServer(("0.0.0.0", self._port), Handler)
        self._thread = threading.Thread(
            target=self._server.serve_forever,
            name="scheduler-observer-http",
            daemon=True,
        )
        self._thread.start()
        logger.info("Scheduler observer HTTP listening on :%d/status", self._port)
