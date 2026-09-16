"""Deterministic SHA-256 manifest builder and verifier for evidence bundles."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_bundle_manifest(
    bundle_dir: Path,
    *,
    metadata: dict[str, object],
) -> dict[str, object]:
    """Compute SHA-256 checksums for all files inside bundle_dir (excluding manifest.json)."""
    files: dict[str, dict[str, object]] = {}
    for p in sorted(bundle_dir.rglob("*")):
        if p.is_file() and p.name != "manifest.json":
            rel = p.relative_to(bundle_dir).as_posix()
            files[rel] = {
                "sha256": file_sha256(p),
                "bytes": p.stat().st_size,
            }
    manifest: dict[str, object] = {
        **metadata,
        "files": files,
    }
    (bundle_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return manifest
