import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.package import create_release


class PackageTests(unittest.TestCase):
    def test_release_contains_service_and_shared_code_with_matching_digest(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            manifest_path = create_release("reference_api", output, "test-1", "abc123")
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            archive_path = output / "release.zip"

            self.assertEqual(
                hashlib.sha256(archive_path.read_bytes()).hexdigest(),
                manifest["sha256"],
            )
            with zipfile.ZipFile(archive_path) as archive:
                names = archive.namelist()
                packaged_metadata = json.loads(
                    archive.read("delivery_api/release_metadata.json")
                )
            self.assertIn("reference_api/app.py", names)
            self.assertIn("delivery_api/server.py", names)
            self.assertFalse(any("tests/" in name for name in names))
            self.assertEqual(
                packaged_metadata,
                {"service": "reference-api", "version": "test-1", "commit": "abc123"},
            )

    def test_second_consumer_can_be_packaged_by_the_same_tool(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            manifest_path = create_release("second_service", output, "test-2", "def456")

            self.assertEqual(
                json.loads(manifest_path.read_text(encoding="utf-8"))["service"],
                "second-service",
            )
            with zipfile.ZipFile(output / "release.zip") as archive:
                self.assertIn("second_service/app.py", archive.namelist())

    def test_service_name_cannot_escape_source_directory(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                create_release("../outside", Path(directory), "test", "abc123")


if __name__ == "__main__":
    unittest.main()
