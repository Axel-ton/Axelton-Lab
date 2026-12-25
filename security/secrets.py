"""Secret-handling policy helpers; secrets never belong in source control."""
FORBIDDEN_SECRET_PATHS = (".env", "secrets.json", "credentials.json")

def assert_not_secret_value(value: str) -> None:
    lowered = value.lower()
    if any(marker in lowered for marker in ("-----begin private key-----", "ghp_", "github_pat_", "sk-")):
        raise ValueError("Potential credential detected; do not store secrets in source control.")
