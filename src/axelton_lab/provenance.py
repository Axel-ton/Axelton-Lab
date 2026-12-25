"""Minimal provenance primitives. These record hashes; they do not prove authorship."""

from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path
from typing import Any
import json


def sha256_bytes(data: bytes) -> str:
    """Return a lowercase SHA-256 hex digest."""
    return sha256(data).hexdigest()


def sha256_file(path: str | Path) -> str:
    """Hash a file without loading the entire file into memory."""
    digest = sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


@dataclass(frozen=True)
class ProvenanceManifest:
    asset_name: str
    sha256: str
    media_type: str = "application/octet-stream"
    source_note: str = ""
    schema_version: str = "0.1"

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2, sort_keys=True)


def manifest_for_file(path: str | Path, *, media_type: str = "application/octet-stream",
                      source_note: str = "") -> ProvenanceManifest:
    file_path = Path(path)
    return ProvenanceManifest(
        asset_name=file_path.name,
        sha256=sha256_file(file_path),
        media_type=media_type,
        source_note=source_note,
    )
