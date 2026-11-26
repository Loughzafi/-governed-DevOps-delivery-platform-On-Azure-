import json
import threading
import unittest
from urllib.request import urlopen

from delivery_api.server import create_server


class SecondServiceTests(unittest.TestCase):
    def test_second_service_identifies_itself(self) -> None:
        server = create_server("second-service")
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with urlopen(f"http://127.0.0.1:{server.server_port}/version") as response:
                self.assertEqual(json.load(response)["service"], "second-service")
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
