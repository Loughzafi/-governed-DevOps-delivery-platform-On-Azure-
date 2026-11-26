import argparse
import hashlib
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path
from urllib.request import urlopen

from package import create_release


ENVIRONMENTS = ("development", "staging", "production")
HEALTH_TIMEOUT_SECONDS = 10


def _available_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _request_json(url: str) -> dict[str, str]:
    with urlopen(url, timeout=1) as response:
        return json.load(response)


def _wait_for_health(process: subprocess.Popen[str], base_url: str) -> None:
    deadline = time.monotonic() + HEALTH_TIMEOUT_SECONDS
    last_error: OSError | None = None
    while time.monotonic() < deadline:
        if process.poll() is not None:
            output, _ = process.communicate()
            raise RuntimeError(f"Sample service exited before becoming healthy: {output.strip()}")
        try:
            if _request_json(f"{base_url}/healthz") == {"status": "ok"}:
                return
        except OSError as error:
            last_error = error
        time.sleep(0.1)
    raise RuntimeError(f"Sample service health check timed out: {last_error}")


def _verify_environment(
    archive_path: Path,
    manifest: dict[str, str],
    environment: str,
    deploy_root: Path,
    service: str,
) -> None:
    actual_digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    if actual_digest != manifest["sha256"]:
        raise RuntimeError(f"{environment}: release archive does not match its manifest.")

    app_root = deploy_root / environment
    app_root.mkdir(parents=True)
    with zipfile.ZipFile(archive_path) as archive:
        archive.extractall(app_root)

    port = _available_port()
    process_environment = os.environ.copy()
    process_environment.update(
        {
            "PORT": str(port),
            "PYTHONPATH": str(app_root),
            "PYTHONUNBUFFERED": "1",
        }
    )
    process = subprocess.Popen(
        [sys.executable, "-m", f"{service}.app"],
        cwd=app_root,
        env=process_environment,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    base_url = f"http://127.0.0.1:{port}"
    try:
        _wait_for_health(process, base_url)
        actual_version = _request_json(f"{base_url}/version")
        expected_version = {
            "service": manifest["service"],
            "version": manifest["version"],
            "commit": manifest["commit"],
        }
        if actual_version != expected_version:
            raise RuntimeError(
                f"{environment}: version endpoint did not match packaged release metadata."
            )
    finally:
        process.terminate()
        try:
            process.communicate(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate()

    print(f"PASS {environment}: health and release identity verified; sha256={actual_digest}")


def simulate(service: str, version: str, commit: str) -> None:
    with tempfile.TemporaryDirectory(prefix="delivery-promotion-") as temporary_directory:
        root = Path(temporary_directory)
        artifact_directory = root / "artifact"
        manifest_path = create_release(service, artifact_directory, version, commit)
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        archive_path = artifact_directory / "release.zip"
        for environment in ENVIRONMENTS:
            _verify_environment(
                archive_path=archive_path,
                manifest=manifest,
                environment=environment,
                deploy_root=root / "environments",
                service=service,
            )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Simulate artifact promotion through local development, staging, and production."
    )
    parser.add_argument("--service", default="reference_api")
    parser.add_argument("--version", default="local-simulation")
    parser.add_argument("--commit", default="working-tree")
    args = parser.parse_args()
    try:
        simulate(args.service, args.version, args.commit)
    except (OSError, RuntimeError, ValueError, zipfile.BadZipFile) as error:
        print(f"Promotion simulation failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
