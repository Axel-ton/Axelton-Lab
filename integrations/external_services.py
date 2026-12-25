"""External service boundary. Implementations must declare scopes and side effects."""
from typing import Protocol, Any


class ExternalService(Protocol):
    name: str
    required_scopes: tuple[str, ...]

    def prepare(self, operation: str, payload: dict[str, Any]) -> dict[str, Any]:
        """Prepare an operation for review; must not commit the external side effect."""
        ...

    def execute(self, operation: str, payload: dict[str, Any], *, approved: bool) -> dict[str, Any]:
        """Execute only after explicit approval has been validated by the caller."""
        ...
