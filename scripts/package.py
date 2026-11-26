import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SERVICE_NAME_PATTERN = re.compile(r"[a-z][a-z0-9_]*\Z")


def create_release(service: str, output: Path, version: str, commit: str) -> Path:
    if not SERVICE_NAME_PATTERN.fullmatch(service):
        raise ValueError("Service name must contain only lowercase letters, digits, and underscores.")

    source_root = REPOSITORY_ROOT / "src"
    service_root = source_root / service
    shared_root = source_root / "delivery_api"
    if not service_root.is_dir() or not (service_root / "app.py").is_file():
        raise FileNotFoundError(f"Service source not found: {service_root}")
    if not shared_root.is_dir():
        raise FileNotFoundError(f"Shared API source not found: {shared_root}")

    output.mkdir(parents=True, exist_ok=True)
    archive_path = output / "release.zip"
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for package_root in (service_root, shared_root):
            for source_file in sorted(package_root.rglob("*.py")):
                archive_name = source_file.relative_to(source_root).as_posix()
                archive.write(source_file, archive_name)
        packaged_metadata = {
            "service": service.replace("_", "-"),
            "version": version,
            "commit": commit,
        }
        archive.writestr(
            "delivery_api/release_metadata.json",
            json.dumps(packaged_metadata, indent=2) + "\n",
        )

    digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    manifest = {
        "format": 1,
        "service": service.replace("_", "-"),
        "version": version,
        "commit": commit,
        "sha256": digest,
    }
    manifest_path = output / "release.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Package a sample service and write a SHA-256 manifest.")
    parser.add_argument("--service", required=True, help="Python service package under src/")
    parser.add_argument("--output", type=Path, required=True, help="Output directory")
    parser.add_argument("--version", required=True, help="Build version")
    parser.add_argument("--commit", required=True, help="Source commit identifier")
    args = parser.parse_args()

    try:
        manifest_path = create_release(args.service, args.output, args.version, args.commit)
    except (OSError, ValueError) as error:
        print(f"Packaging failed: {error}", file=sys.stderr)
        return 1

    print(f"Release manifest written to {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
