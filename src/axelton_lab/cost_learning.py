"""Comparable, repeat-run cost observations with one-time costs kept separate."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import json
import math
from pathlib import Path
from typing import Iterable
from uuid import uuid4


@dataclass(frozen=True)
class ResourceDelta:
    """Signed resource difference; positive and negative values are both meaningful."""
    time_seconds: float = 0.0
    energy_units: float = 0.0
    compute_units: float = 0.0
    money_minor_units: float = 0.0

    def __post_init__(self) -> None:
        for name, value in asdict(self).items():
            if not math.isfinite(value):
                raise ValueError(f"{name} must be finite.")


@dataclass(frozen=True)
class ResourceVector:
    """Non-negative resource quantities; unlike units are never combined."""
    time_seconds: float = 0.0
    energy_units: float = 0.0
    compute_units: float = 0.0
    money_minor_units: float = 0.0

    def __post_init__(self) -> None:
        for name, value in asdict(self).items():
            if not math.isfinite(value) or value < 0:
                raise ValueError(f"{name} must be a finite, non-negative value.")

    def difference(self, other: "ResourceVector") -> ResourceDelta:
        """Return self minus other as a signed delta."""
        return ResourceDelta(
            time_seconds=self.time_seconds - other.time_seconds,
            energy_units=self.energy_units - other.energy_units,
            compute_units=self.compute_units - other.compute_units,
            money_minor_units=self.money_minor_units - other.money_minor_units,
        )

    @classmethod
    def average(cls, values: Iterable["ResourceVector"]) -> "ResourceVector":
        items = tuple(values)
        if not items:
            raise ValueError("Cannot average an empty resource collection.")
        count = len(items)
        return cls(
            time_seconds=sum(item.time_seconds for item in items) / count,
            energy_units=sum(item.energy_units for item in items) / count,
            compute_units=sum(item.compute_units for item in items) / count,
            money_minor_units=sum(item.money_minor_units for item in items) / count,
        )


@dataclass(frozen=True)
class CostObservation:
    mission_family: str
    method_id: str
    context_fingerprint: str
    predicted_run_cost: ResourceVector
    actual_run_cost: ResourceVector
    outcome_verified: bool
    discovery_cost: ResourceVector = field(default_factory=ResourceVector)
    setup_cost: ResourceVector = field(default_factory=ResourceVector)
    observation_id: str = field(default_factory=lambda: str(uuid4()))
    recorded_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def __post_init__(self) -> None:
        if not self.mission_family.strip() or not self.method_id.strip():
            raise ValueError("Cost observations require a mission family and method ID.")
        if not self.context_fingerprint.strip():
            raise ValueError("Cost observations require a context fingerprint.")

    @property
    def variance(self) -> ResourceDelta:
        """Actual minus predicted; positive values indicate an overrun."""
        return self.actual_run_cost.difference(self.predicted_run_cost)


@dataclass(frozen=True)
class CostSummary:
    verified_run_count: int
    first_verified_run: ResourceVector
    latest_verified_run: ResourceVector
    average_verified_run: ResourceVector
    savings_first_to_latest: ResourceDelta
    initial_discovery_cost: ResourceVector
    initial_setup_cost: ResourceVector


class JsonlCostLedger:
    """Single-writer JSONL ledger; failed runs are retained but excluded from savings."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def append(self, observation: CostObservation) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(asdict(observation), sort_keys=True) + "\n")

    def all_records(self) -> tuple[CostObservation, ...]:
        if not self.path.exists():
            return ()
        records: list[CostObservation] = []
        with self.path.open("r", encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, start=1):
                if not line.strip():
                    continue
                try:
                    payload = json.loads(line)
                    for field_name in (
                        "predicted_run_cost", "actual_run_cost",
                        "discovery_cost", "setup_cost",
                    ):
                        payload[field_name] = ResourceVector(**payload[field_name])
                    records.append(CostObservation(**payload))
                except (TypeError, ValueError, KeyError, json.JSONDecodeError) as exc:
                    raise ValueError(f"Invalid cost ledger record on line {line_number}.") from exc
        return tuple(records)

    def summarize(
        self,
        *,
        mission_family: str,
        method_id: str,
        context_fingerprint: str,
    ) -> CostSummary | None:
        """Compare only verified runs of the same method in the same context."""
        matching = tuple(
            item for item in self.all_records()
            if item.mission_family == mission_family
            and item.method_id == method_id
            and item.context_fingerprint == context_fingerprint
        )
        verified = tuple(item for item in matching if item.outcome_verified)
        if not verified:
            return None
        first = verified[0].actual_run_cost
        latest = verified[-1].actual_run_cost
        initial = matching[0] if matching else verified[0]
        return CostSummary(
            verified_run_count=len(verified),
            first_verified_run=first,
            latest_verified_run=latest,
            average_verified_run=ResourceVector.average(item.actual_run_cost for item in verified),
            savings_first_to_latest=first.difference(latest),
            initial_discovery_cost=initial.discovery_cost,
            initial_setup_cost=initial.setup_cost,
        )
