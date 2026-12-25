"""Provider-neutral AI interface."""
from typing import Protocol, Any


class AIProvider(Protocol):
    def generate(self, prompt: str, *, context: dict[str, Any] | None = None) -> str:
        """Return a draft or recommendation; do not perform external actions."""
        ...
