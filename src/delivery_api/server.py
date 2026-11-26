import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


def _packaged_metadata() -> dict[str, str]:
    metadata_path = Path(__file__).with_name("release_metadata.json")
    if not metadata_path.is_file():
        return {}
    return json.loads(metadata_path.read_text(encoding="utf-8"))


def create_server(service_name: str, host: str = "127.0.0.1", port: int = 0) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            if self.path == "/healthz":
                self._send_json(200, {"status": "ok"})
            elif self.path == "/version":
                metadata = _packaged_metadata()
                self._send_json(
                    200,
                    {
                        "service": metadata.get("service", service_name),
                        "version": os.getenv("RELEASE_VERSION", metadata.get("version", "local")),
                        "commit": os.getenv("SOURCE_COMMIT", metadata.get("commit", "working-tree")),
                    },
                )
            else:
                self._send_json(404, {"error": "not found"})

        def _send_json(self, status: int, payload: dict[str, str]) -> None:
            body = json.dumps(payload, sort_keys=True).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

    return ThreadingHTTPServer((host, port), Handler)


def serve(service_name: str) -> None:
    port = int(os.getenv("PORT", "8000"))
    server = create_server(service_name, host="0.0.0.0", port=port)
    print(f"{service_name} listening on port {port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
