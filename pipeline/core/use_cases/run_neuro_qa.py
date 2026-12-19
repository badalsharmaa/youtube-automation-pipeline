"""Use case: Run Neuro-QA & psychoacoustic validation on a rendered video."""

from __future__ import annotations

from pathlib import Path

from pipeline.core.domain.models import QualityReport, RenderManifest
from pipeline.core.domain.rules import validate_neuro_qa
from pipeline.core.ports.qa_port import QAInspectorPort


def run_neuro_qa(
    manifest: RenderManifest,
    video_path: Path,
    inspector: QAInspectorPort,
) -> QualityReport:
    """Inspect rendered video audio and validate all Neuro-QA guardrails."""
    metrics = inspector.inspect_audio(video_path)
    return validate_neuro_qa(manifest, metrics)
