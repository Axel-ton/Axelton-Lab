"""Explicit, scoped context assembly. Do not load private data implicitly."""
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ContextBundle:
    purpose: str
    items: dict[str, Any] = field(default_factory=dict)
    source_refs: list[str] = field(default_factory=list)
    excluded: list[str] = field(default_factory=list)
