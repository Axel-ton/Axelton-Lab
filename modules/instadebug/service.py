"""Small, dependency-free diagnostic intake for participating services.

This MVP records structured events in memory. It does not capture packets,
execute repairs, persist evidence, or claim independent verification.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from threading import RLock
from time import monotonic_ns
from typing import Iterable
from uuid import uuid4


class DiagnosticLevel(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


@dataclass(frozen=True, slots=True)
class DiagnosticEvent:
    event_id: str
    service: str
    level: DiagnosticLevel
    message: str
    occurred_at: str
    monotonic_ns: int
    correlation_id: str | None = None
    evidence_ref: str | None = None

    @classmethod
    def create(
        cls,
        *,
        service: str,
        level: DiagnosticLevel,
        message: str,
        correlation_id: str | None = None,
        evidence_ref: str | None = None,
    ) -> "DiagnosticEvent":
        service = service.strip()
        message = message.strip()
        if not service:
            raise ValueError("service must not be empty")
        if not message:
            raise ValueError("message must not be empty")
        return cls(
            event_id=str(uuid4()),
            service=service,
            level=level,
            message=message,
            occurred_at=datetime.now(timezone.utc).isoformat(),
            monotonic_ns=monotonic_ns(),
            correlation_id=correlation_id,
            evidence_ref=evidence_ref,
        )


@dataclass(frozen=True, slots=True)
class ServiceHealth:
    service: str
    state: str
    last_seen_at: str
    event_count: int


@dataclass
class InstaDebug:
    """Thread-safe, bounded diagnostic intake; failures must not block callers."""

    max_events: int = 1000
    _events: list[DiagnosticEvent] = field(default_factory=list, init=False, repr=False)
    _lock: RLock = field(default_factory=RLock, init=False, repr=False)

    def __post_init__(self) -> None:
        if self.max_events < 1:
            raise ValueError("max_events must be at least 1")

    def report(
        self,
        *,
        service: str,
        level: DiagnosticLevel,
        message: str,
        correlation_id: str | None = None,
        evidence_ref: str | None = None,
    ) -> DiagnosticEvent:
        event = DiagnosticEvent.create(
            service=service,
            level=level,
            message=message,
            correlation_id=correlation_id,
            evidence_ref=evidence_ref,
        )
        with self._lock:
            self._events.append(event)
            overflow = len(self._events) - self.max_events
            if overflow > 0:
                del self._events[:overflow]
        return event

    def events(self, *, service: str | None = None) -> tuple[DiagnosticEvent, ...]:
        with self._lock:
            snapshot = tuple(self._events)
        if service is None:
            return snapshot
        return tuple(event for event in snapshot if event.service == service)

    def health(self, service: str) -> ServiceHealth:
        matches = self.events(service=service)
        if not matches:
            return ServiceHealth(service, "UNKNOWN", "", 0)
        latest = matches[-1]
        state = "FAILING" if latest.level in {DiagnosticLevel.ERROR, DiagnosticLevel.CRITICAL} else "OBSERVED"
        return ServiceHealth(service, state, latest.occurred_at, len(matches))

    def clear(self) -> None:
        """Clear volatile events. Callers must preserve evidence before doing so."""
        with self._lock:
            self._events.clear()
