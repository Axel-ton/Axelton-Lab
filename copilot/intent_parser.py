"""Intent parsing interface; provider implementation is deliberately separate."""
from dataclasses import dataclass, field


@dataclass
class ParsedIntent:
    goal: str
    domain: str = "general"
    constraints: list[str] = field(default_factory=list)
    confidence: float | None = None
    needs_clarification: bool = False
