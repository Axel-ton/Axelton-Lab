import hashlib
import json

from verification.engine import load_record, verify_record


def make_record(tmp_path):
    evidence = tmp_path / "result.txt"
    evidence.write_text("operation completed", encoding="utf-8")
    return {
        "schema_version": 1,
        "run_id": "run-001",
        "task_id": "task-001",
        "action": "generate-report",
        "outcome": "success",
        "assertions": [{"id": "output-exists", "expected": True, "observed": True, "passed": True}],
        "evidence": [{
            "path": "result.txt",
            "sha256": hashlib.sha256(evidence.read_bytes()).hexdigest(),
        }],
    }


def test_complete_record_is_verified(tmp_path):
    report = verify_record(make_record(tmp_path), tmp_path)
    assert report.status == "VERIFIED"
    assert report.assertions_passed == 1
    assert report.evidence_verified == 1


def test_assertion_claim_is_recomputed(tmp_path):
    record = make_record(tmp_path)
    record["assertions"][0].update(expected="complete", observed="partial", passed=True)
    report = verify_record(record, tmp_path)
    assert report.status == "FAILED"
    assert any(item["code"] == "ASSERTION_RESULT_MISMATCH" for item in report.findings)


def test_missing_evidence_is_unverified(tmp_path):
    record = make_record(tmp_path)
    (tmp_path / "result.txt").unlink()
    report = verify_record(record, tmp_path)
    assert report.status == "UNVERIFIED"
    assert any(item["code"] == "EVIDENCE_MISSING" for item in report.findings)


def test_tampered_evidence_fails(tmp_path):
    record = make_record(tmp_path)
    (tmp_path / "result.txt").write_text("changed", encoding="utf-8")
    report = verify_record(record, tmp_path)
    assert report.status == "FAILED"
    assert any(item["code"] == "EVIDENCE_HASH_MISMATCH" for item in report.findings)


def test_failed_assertion_fails(tmp_path):
    record = make_record(tmp_path)
    record["assertions"][0]["passed"] = False
    report = verify_record(record, tmp_path)
    assert report.status == "FAILED"


def test_path_traversal_is_rejected(tmp_path):
    record = make_record(tmp_path)
    record["evidence"][0]["path"] = "../outside.txt"
    report = verify_record(record, tmp_path)
    assert report.status == "FAILED"
    assert any(item["code"] == "UNSAFE_EVIDENCE_PATH" for item in report.findings)


def test_partial_record_remains_unverified(tmp_path):
    record = make_record(tmp_path)
    record["outcome"] = "partial"
    report = verify_record(record, tmp_path)
    assert report.status == "UNVERIFIED"


def test_load_record_rejects_non_object(tmp_path):
    path = tmp_path / "record.json"
    path.write_text(json.dumps(["not", "an", "object"]), encoding="utf-8")
    try:
        load_record(path)
    except ValueError as exc:
        assert "JSON object" in str(exc)
    else:
        raise AssertionError("expected ValueError")
