"""Word-level caption alignment port."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from pipeline.core.domain.models import WordTimestamp


class CaptionPort(Protocol):
    """Interface for forced-alignment / speech-to-word-timestamp providers."""

    def align(self, audio_path: Path) -> list[WordTimestamp]:
        """Return word-level timestamps for animated captions."""
        ...
