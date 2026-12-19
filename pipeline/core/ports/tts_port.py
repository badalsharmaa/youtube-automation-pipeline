"""Text-to-Speech synthesis port."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from pipeline.core.domain.models import AudioResult


class TTSPort(Protocol):
    """Interface for voiceover synthesis providers (Piper, Kokoro, ElevenLabs)."""

    def synthesize(self, text: str, voice_cfg: dict, out_path: Path) -> AudioResult:
        """Synthesize narration text into an audio file."""
        ...
