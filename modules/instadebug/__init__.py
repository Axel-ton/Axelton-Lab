"""InstaDebug: shared, fail-open diagnostic primitives."""

from .service import DiagnosticEvent, DiagnosticLevel, InstaDebug, ServiceHealth

__all__ = ["DiagnosticEvent", "DiagnosticLevel", "InstaDebug", "ServiceHealth"]
