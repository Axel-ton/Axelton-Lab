"""Validate execution records against assertions and locally available evidence.

This module never executes the action being audited. It checks a declarative record
and hashes evidence files supplied by the caller.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path, PurePosixPath
from typing import Any

_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_ALLOWED_OUTCOMES = {"success", "failure", "partial", "unknown"}


@dataclass(frozen=True)
class VerificationReport:
    schema_version: int
    run_id: str
    task_id: str
    status: str
    outcome: str
    assertions_total: int
    assertions_passed: int
    evidence_total: int
    evidence_verified: int
    findings: tuple[dict[str, str], ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _finding(code: str, message: str) -> dict[str, str]:
    return {"code": code, "message": message}


def _safe_evidence_path(root: Path, relative: str) -> Path | None:
    candidate = PurePosixPath(relative)
    if candidate.is_absolute() or not candidate.parts or any(
        part in {"", ".", ".."} for part in candidate.parts
    ):
        return None
    base = root.resolve()
    target = (base / Path(*candidate.parts)).resolve()
    try:
        target.relative_to(base)
    except ValueError:
        return None
    return target


def verify_record(record: dict[str, Any], evidence_root: str | Path = ".") -> VerificationReport:
    """Verify a parsed execution record without running any recorded command."""
    findings: list[dict[str, str]] = []
    root = Path(evidence_root)

    required = ("schema_version", "run_id", "task_id", "action", "outcome", "assertions", "evidence")
    missing = [key for key in required if key not in record]
    for key in missing:
        findings.append(_finding("MISSING_FIELD", f"Required field is missing: {key}"))

    schema_version = record.get("schema_version", 0)
    if schema_version != 1:
        findings.append(_finding("UNSUPPORTED_SCHEMA", "schema_version must equal 1"))

    outcome = record.get("outcome", "unknown")
    if not isinstance(outcome, str) or outcome not in _ALLOWED_OUTCOMES:
        findings.append(_finding("INVALID_OUTCOME", "outcome must be success, failure, partial, or unknown"))
        outcome = "unknown"

    for key in ("run_id", "task_id", "action"):
        if not isinstance(record.get(key), str) or not record[key].strip():
            findings.append(_finding("INVALID_FIELD", f"{key} must be a non-empty string"))

    assertions = record.get("assertions")
    if not isinstance(assertions, list):
        findings.append(_finding("INVALID_ASSERTIONS", "assertions must be a list"))
        assertions = []

    passed = 0
    for index, assertion in enumerate(assertions):
        if (
            not isinstance(assertion, dict)
            or not isinstance(assertion.get("id"), str)
            or not assertion["id"].strip()
            or "expected" not in assertion
            or "observed" not in assertion
            or not isinstance(assertion.get("passed"), bool)
        ):
            findings.append(_finding("INVALID_ASSERTION", f"assertions[{index}] must contain id, expected, observed, and boolean passed fields"))
            continue
        independently_passed = assertion["expected"] == assertion["observed"]
        if assertion["passed"] != independently_passed:
            findings.append(_finding("ASSERTION_RESULT_MISMATCH", f"Assertion {assertion['id']} claimed passed={assertion['passed']} but expected/observed comparison was {independently_passed}"))
        if independently_passed:
            passed += 1
        else:
            findings.append(_finding("ASSERTION_FAILED", f"Assertion {assertion['id']} expected and observed values differ"))

    evidence = record.get("evidence")
    if not isinstance(evidence, list):
        findings.append(_finding("INVALID_EVIDENCE", "evidence must be a list"))
        evidence = []

    evidence_verified = 0
    for index, item in enumerate(evidence):
        if not isinstance(item, dict):
            findings.append(_finding("INVALID_EVIDENCE_ITEM", f"evidence[{index}] must be an object"))
            continue
        relative = item.get("path")
        expected_hash = item.get("sha256")
        if not isinstance(relative, str) or not relative:
            findings.append(_finding("INVALID_EVIDENCE_PATH", f"evidence[{index}].path must be a non-empty relative path"))
            continue
        if not isinstance(expected_hash, str) or not _SHA256_RE.fullmatch(expected_hash):
            findings.append(_finding("INVALID_EVIDENCE_HASH", f"evidence[{index}].sha256 must be 64 lowercase hex characters"))
            continue
        target = _safe_evidence_path(root, relative)
        if target is None:
            findings.append(_finding("UNSAFE_EVIDENCE_PATH", f"Evidence path is absolute or escapes the evidence root: {relative}"))
            continue
        if not target.is_file():
            findings.append(_finding("EVIDENCE_MISSING", f"Evidence file is missing or not a regular file: {relative}"))
            continue
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        if digest != expected_hash:
            findings.append(_finding("EVIDENCE_HASH_MISMATCH", f"SHA-256 mismatch for evidence file: {relative}"))
            continue
        evidence_verified += 1

    hard_failure = outcome == "failure" or any(
        item["code"] in {"ASSERTION_FAILED", "ASSERTION_RESULT_MISMATCH", "EVIDENCE_HASH_MISMATCH", "UNSAFE_EVIDENCE_PATH"}
        for item in findings
    )
    complete = (
        not findings
        and outcome == "success"
        and bool(assertions)
        and passed == len(assertions)
        and bool(evidence)
        and evidence_verified == len(evidence)
    )
    status = "VERIFIED" if complete else ("FAILED" if hard_failure else "UNVERIFIED")

    return VerificationReport(
        schema_version=1,
        run_id=str(record.get("run_id", "")),
        task_id=str(record.get("task_id", "")),
        status=status,
        outcome=outcome,
        assertions_total=len(assertions),
        assertions_passed=passed,
        evidence_total=len(evidence),
        evidence_verified=evidence_verified,
        findings=tuple(findings),
    )


def load_record(path: str | Path) -> dict[str, Any]:
    """Load a UTF-8 JSON record and require a top-level object."""
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("Execution record must be a JSON object")
    return value
