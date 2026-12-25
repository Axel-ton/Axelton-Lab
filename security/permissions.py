from dataclasses import dataclass

@dataclass(frozen=True)
class PermissionDecision:
    allowed: bool
    reason: str

def require_human_approval(*, approved: bool, action: str) -> PermissionDecision:
    if not approved:
        return PermissionDecision(False, f'Human approval required for: {action}')
    return PermissionDecision(True, 'Explicit approval supplied.')
