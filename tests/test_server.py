import json
import os
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import urlopen
from unittest.mock import patch

from delivery_api.server import create_server


class ServerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.server = create_server("test-api")
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base_url = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def test_health_endpoint_returns_ok(self) -> None:
        with urlopen(f"{self.base_url}/healthz") as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(json.load(response), {"status": "ok"})
            self.assertEqual(response.headers["X-Content-Type-Options"], "nosniff")

    def test_version_endpoint_reports_release_metadata(self) -> None:
        with patch.dict(os.environ, {"RELEASE_VERSION": "42", "SOURCE_COMMIT": "abc123"}):
            with urlopen(f"{self.base_url}/version") as response:
                self.assertEqual(
                    json.load(response),
                    {"service": "test-api", "version": "42", "commit": "abc123"},
                )

    def test_unknown_path_returns_not_found(self) -> None:
        with self.assertRaises(HTTPError) as raised:
            urlopen(f"{self.base_url}/missing")
        self.assertEqual(raised.exception.code, 404)
        self.assertEqual(json.load(raised.exception), {"error": "not found"})


if __name__ == "__main__":
    unittest.main()
