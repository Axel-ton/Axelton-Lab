"""Append-only mission memory indexed by concise, searchable tags."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Iterable
from uuid import uuid4

from .mission import validate_mission_tag


@dataclass(frozen=True)
class MissionMemory:
    tag: str
    objective: str
    full_reasoning: str
    method: tuple[str, ...] = ()
    evidence_refs: tuple[str, ...] = ()
    validation_status: str = "unvalidated"
    record_id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def __post_init__(self) -> None:
        object.__setattr__(self, "tag", validate_mission_tag(self.tag))
        if not self.objective.strip() or not self.full_reasoning.strip():
            raise ValueError("Mission memory requires the objective and full reasoning record.")


class JsonlMissionMemoryStore:
    """Small local append-only store; each tag points to its complete record."""
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def append(self, record: MissionMemory) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = asdict(record)
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(payload, sort_keys=True) + "\n")

    def find_by_tag(self, tag: str) -> list[MissionMemory]:
        needle = " ".join(validate_mission_tag(tag).casefold().split())
        if not self.path.exists():
            return []
        matches: list[MissionMemory] = []
        with self.path.open("r", encoding="utf-8") as stream:
            for line in stream:
                if not line.strip():
                    continue
                payload = json.loads(line)
                candidate = " ".join(payload["tag"].casefold().split())
                if candidate == needle:
                    for key in ("method", "evidence_refs"):
                        payload[key] = tuple(payload.get(key, ()))
                    matches.append(MissionMemory(**payload))
        return matches

    def all_records(self) -> Iterable[MissionMemory]:
        if not self.path.exists():
            return ()
        records: list[MissionMemory] = []
        with self.path.open("r", encoding="utf-8") as stream:
            for line in stream:
                if line.strip():
                    payload = json.loads(line)
                    payload["method"] = tuple(payload.get("method", ()))
                    payload["evidence_refs"] = tuple(payload.get("evidence_refs", ()))
                    records.append(MissionMemory(**payload))
        return tuple(records)
