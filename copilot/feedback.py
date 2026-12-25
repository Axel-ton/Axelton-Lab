"""Capture user feedback without silently rewriting source records."""
from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class FeedbackRecord:
    subject_id: str
    rating: int | None = None
    comment: str = ""
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
