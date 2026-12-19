"""Visual scene asset generation port."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from pipeline.core.domain.models import VideoFormat


class VisualPort(Protocol):
    """Interface for visual asset providers (charts, Nano Banana, Veo 3)."""

    def generate_scene(
        self, prompt: str, aspect: VideoFormat, out_path: Path
    ) -> Path:
        """Generate a visual asset for a scene and return its path."""
        ...
