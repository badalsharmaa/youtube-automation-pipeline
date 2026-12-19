"""Audio QA inspection port."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from pipeline.core.domain.models import AudioMetrics


class QAInspectorPort(Protocol):
    """Interface for inspecting rendered video audio metrics."""

    def inspect_audio(self, video_path: Path) -> AudioMetrics:
        """Measure integrated LUFS, true peak dBTP, and silence gaps."""
        ...
