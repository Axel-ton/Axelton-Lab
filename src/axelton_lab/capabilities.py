"""Descriptive capability registry; discovery never implies installation or authority."""
from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class CapabilityStatus(StrEnum):
    DISCOVERED = "discovered"
    TESTED = "tested"
    VALIDATED = "validated"
    UNAVAILABLE = "unavailable"
    DEPRECATED = "deprecated"


@dataclass(frozen=True)
class CapabilityDescriptor:
    capability_id: str
    name: str
    description: str
    input_contract: str
    output_contract: str
    required_permissions: tuple[str, ...] = ()
    status: CapabilityStatus = CapabilityStatus.DISCOVERED
    source_ref: str = ""
    version: str = ""


class CapabilityRegistry:
    def __init__(self) -> None:
        self._items: dict[str, CapabilityDescriptor] = {}

    def register(self, capability: CapabilityDescriptor) -> None:
        if capability.capability_id in self._items:
            raise ValueError(f"Capability already registered: {capability.capability_id}")
        self._items[capability.capability_id] = capability

    def get(self, capability_id: str) -> CapabilityDescriptor | None:
        return self._items.get(capability_id)

    def eligible(self, *, granted_permissions: set[str]) -> tuple[CapabilityDescriptor, ...]:
        """Return validated capabilities whose declared permissions are already granted."""
        return tuple(
            item for item in self._items.values()
            if item.status == CapabilityStatus.VALIDATED
            and set(item.required_permissions).issubset(granted_permissions)
        )

    def all(self) -> tuple[CapabilityDescriptor, ...]:
        return tuple(self._items.values())
