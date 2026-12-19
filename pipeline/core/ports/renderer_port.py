"""Headless video renderer port."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from pipeline.core.domain.models import RenderManifest


class RendererPort(Protocol):
    """Interface for video composition renderers (Remotion, ffmpeg)."""

    def render(self, manifest: RenderManifest, template_id: str) -> Path:
        """Render a manifest using the specified template and return video path."""
        ...
