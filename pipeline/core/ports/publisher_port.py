"""YouTube publisher port."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from pipeline.core.domain.models import (
    ChannelProfile,
    PublishMetadata,
    PublishResult,
)


class PublisherPort(Protocol):
    """Interface for uploading videos to YouTube with channel isolation."""

    def upload(
        self,
        channel: ChannelProfile,
        video_path: Path,
        thumb_path: Path | None,
        meta: PublishMetadata,
    ) -> PublishResult:
        """Upload video and thumbnail to the verified channel."""
        ...
