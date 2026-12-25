from axelton_lab.models import MicroAction
from axelton_lab.provenance import sha256_bytes
from axelton_lab.workflows import create_workflow, validate_workflow
from axelton_lab.music import TrackMetadata, validate_track


def test_workflow_accepts_nonempty_action_list():
    record = create_workflow("release preparation", [MicroAction("Collect track metadata")])
    assert validate_workflow(record) == []


def test_workflow_rejects_empty_actions():
    record = create_workflow("empty workflow")
    assert "Workflow must contain at least one micro-action." in validate_workflow(record)


def test_sha256_is_deterministic():
    assert sha256_bytes(b"axelton") == sha256_bytes(b"axelton")
    assert len(sha256_bytes(b"axelton")) == 64


def test_track_metadata_requires_title_and_artist():
    assert validate_track(TrackMetadata(title="", primary_artist="")) == [
        "Track title is required.",
        "Primary artist is required.",
    ]
