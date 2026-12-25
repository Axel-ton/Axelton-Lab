"""Music metadata structures. This module does not upload or distribute recordings."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TrackMetadata:
    title: str
    primary_artist: str
    version: str = ""
    isrc: str = ""
    upc: str = ""
    release_date: str = ""
    notes: str = ""


def validate_track(metadata: TrackMetadata) -> list[str]:
    """Validate minimum descriptive metadata without inventing identifiers."""
    issues: list[str] = []
    if not metadata.title.strip():
        issues.append("Track title is required.")
    if not metadata.primary_artist.strip():
        issues.append("Primary artist is required.")
    for field_name, value in (("ISRC", metadata.isrc), ("UPC", metadata.upc)):
        if value and not value.isalnum():
            issues.append(f"{field_name} must contain only letters and numbers.")
    return issues
