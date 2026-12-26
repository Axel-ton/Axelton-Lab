import pytest

from modules.project_recovery.gap_analysis import (
    ArtifactRequirement,
    GapAction,
    GapStatus,
    analyze_project_gaps,
)


def test_all_present_project_has_full_completion():
    report = analyze_project_gaps(
        [ArtifactRequirement("src/app.py"), ArtifactRequirement("README.md")],
        ["src/app.py", "README.md"],
    )
    assert report.completion_ratio == 1.0
    assert report.required_missing_count == 0
    assert report.present_count == 2


def test_missing_file_with_recovery_reference_is_recoverable():
    report = analyze_project_gaps(
        [ArtifactRequirement("assets/cover.png", recovery_refs=("archive://cover-v1",))],
        [],
    )
    item = report.items[0]
    assert item.status == GapStatus.RECOVERABLE
    assert item.action == GapAction.RECOVER_FROM_SOURCE
    assert item.evidence_refs == ("archive://cover-v1",)


def test_missing_file_with_specification_is_reconstructable():
    report = analyze_project_gaps(
        [ArtifactRequirement("src/adapter.py", specification_refs=("docs/adapter-contract.md",))],
        [],
    )
    assert report.items[0].status == GapStatus.RECONSTRUCTABLE
    assert report.items[0].action == GapAction.RECONSTRUCT_FROM_SPECIFICATION


def test_missing_file_without_evidence_is_unresolved_not_invented():
    report = analyze_project_gaps([ArtifactRequirement("private/signing-key.pem")], [])
    assert report.items[0].status == GapStatus.UNRESOLVED
    assert report.items[0].action == GapAction.REQUEST_EVIDENCE_OR_INPUT
    assert report.unresolved_paths == ("private/signing-key.pem",)


def test_optional_missing_file_does_not_reduce_completion():
    report = analyze_project_gaps(
        [ArtifactRequirement("README.md"), ArtifactRequirement("examples/demo.wav", required=False)],
        ["README.md"],
    )
    assert report.completion_ratio == 1.0
    assert report.items[1].status == GapStatus.OPTIONAL_MISSING


def test_missing_dependencies_are_reported():
    report = analyze_project_gaps(
        [
            ArtifactRequirement("src/app.py", depends_on=("src/config.py",)),
            ArtifactRequirement("src/config.py"),
        ],
        [],
    )
    assert report.items[0].blocked_by == ("src/config.py",)


@pytest.mark.parametrize(
    "path",
    ["../secret.txt", "/absolute.txt", "C:/secret.txt", "a\\\\b.txt", "a/../b.txt", "."],
)
def test_unsafe_paths_are_rejected(path):
    with pytest.raises(ValueError):
        analyze_project_gaps([ArtifactRequirement(path)], [])


def test_duplicate_requirements_are_rejected():
    with pytest.raises(ValueError, match="Duplicate artifact requirement"):
        analyze_project_gaps([ArtifactRequirement("README.md"), ArtifactRequirement("README.md")], [])


def test_self_dependency_is_rejected():
    with pytest.raises(ValueError, match="cannot depend on itself"):
        analyze_project_gaps([ArtifactRequirement("src/app.py", depends_on=("src/app.py",))], [])
