"""Audio mastering port."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol


class MasterPort(Protocol):
    """Interface for loudness normalization, music ducking, and SFX mixing."""

    def master_audio(
        self,
        video_path: Path,
        music_path: Path | None,
        sfx_cues: tuple[tuple[float, str], ...],
        out_path: Path,
    ) -> Path:
        """Master audio to broadcast standards (-14 LUFS, -1.0 dBTP)."""
        ...
