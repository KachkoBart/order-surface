"""Check the files in each research packet against its SHA-256 manifest."""

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def verify(root=ROOT):
    manifests = sorted(root.glob("studies/*/SHA256.json"))
    if not manifests:
        raise ValueError("No study manifests found")
    for manifest in manifests:
        checksums = json.loads(manifest.read_text(encoding="utf-8"))
        local_files = {file.name for file in manifest.parent.iterdir() if file.is_file()}
        local_files.discard(manifest.name)
        if set(checksums) != local_files:
            raise ValueError(f"Manifest does not cover study files: {manifest.parent.name}")
        for name, expected in checksums.items():
            path = manifest.parent / name
            if path.resolve().parent != manifest.parent or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
                raise ValueError(f"Checksum mismatch: {path.relative_to(root)}")
        yield manifest.parent.name, len(checksums)


def main():
    try:
        for name, count in verify():
            print(f"{name}: {count} files verified")
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
    main()
