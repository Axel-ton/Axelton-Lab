"""Capture user feedback without silently rewriting source records."""
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass
class FeedbackRecord:
    subject_id: str
    rating: int | None = None
    comment: str = ""
    created_at: str = datetime.now(timezone.utc).isoformat()
