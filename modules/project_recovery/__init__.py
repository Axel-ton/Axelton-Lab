"""Evidence-driven project gap analysis."""

from modules.project_recovery.gap_analysis import (
    ArtifactRequirement,
    GapAction,
    GapItem,
    GapReport,
    GapStatus,
    analyze_project_gaps,
)

__all__ = [
    "ArtifactRequirement",
    "GapAction",
    "GapItem",
    "GapReport",
    "GapStatus",
    "analyze_project_gaps",
]
