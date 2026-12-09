from __future__ import annotations

import hashlib
import re
import sys
import tarfile
import zipfile
from pathlib import Path

FORBIDDEN = {
    ".pt",
    ".pth",
    ".ckpt",
    ".onnx",
    ".pkl",
    ".npz",
    ".safetensors",
    ".blend",
    ".glb",
    ".mp4",
}
SECRET_PATTERNS = [
    re.compile(rb"sk_(?:live|test)_[A-Za-z0-9_-]{12,}"),
    re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]
MAX_WHEEL_BYTES = 1_000_000


def members(path: Path) -> list[tuple[str, bytes]]:
    if path.suffix == ".whl":
        with zipfile.ZipFile(path) as archive:
            return [
                (name, archive.read(name)) for name in archive.namelist() if not name.endswith("/")
            ]
    with tarfile.open(path) as archive:
        return [
            (item.name, archive.extractfile(item).read())
            for item in archive.getmembers()
            if item.isfile()
        ]


def main(paths: list[str]) -> None:
    failures: list[str] = []
    for raw in paths:
        path = Path(raw)
        if path.suffix == ".whl" and path.stat().st_size > MAX_WHEEL_BYTES:
            failures.append(f"{path}: wheel exceeds {MAX_WHEEL_BYTES} bytes")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        print(f"{path.name} {path.stat().st_size} sha256={digest}")
        for name, content in members(path):
            print(f"  {name} {len(content)}")
            if Path(name).suffix.lower() in FORBIDDEN:
                failures.append(f"{path}: forbidden artifact {name}")
            if name.startswith(("backend/", "app/")) or "/backend/" in name:
                failures.append(f"{path}: backend module included: {name}")
            if any(pattern.search(content) for pattern in SECRET_PATTERNS):
                failures.append(f"{path}: secret/private-key pattern in {name}")
    if failures:
        raise SystemExit("\n".join(failures))


if __name__ == "__main__":
    main(sys.argv[1:])
