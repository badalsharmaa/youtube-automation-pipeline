"""YouTube Studio MCP publisher adapter with strict channel isolation."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from pipeline.core.domain.models import (
    ChannelProfile,
    PublishMetadata,
    PublishResult,
)
from pipeline.core.domain.rules import validate_channel_isolation


class YouTubeStudioPublisherAdapter:
    """Uploads videos via youtube-studio-mcp after verifying channel_id."""

    def __init__(
        self,
        get_channel_fn: Callable[[], dict],
        upload_fn: Callable[[dict], dict],
    ) -> None:
        self._get_channel = get_channel_fn
        self._upload = upload_fn

    def upload(
        self,
        channel: ChannelProfile,
        video_path: Path,
        thumb_path: Path | None,
        meta: PublishMetadata,
    ) -> PublishResult:
        if not video_path.exists():
            raise FileNotFoundError(f"Video file not found: {video_path}")

        auth_info = self._get_channel()
        auth_channel_id = auth_info.get("channel_id")
        errors = validate_channel_isolation(channel, channel.slug, auth_channel_id)
        if errors:
            raise PermissionError("; ".join(errors))

        payload = {
            "channel_id": channel.channel_id,
            "video_path": str(video_path),
            "thumbnail_path": str(thumb_path) if thumb_path else None,
            "title": meta.title,
            "description": meta.description,
            "tags": list(meta.tags),
            "privacy_status": meta.privacy_status or channel.privacy_status,
            "category_id": meta.category_id or channel.category_id,
            "contains_synthetic_media": meta.contains_synthetic_media,
        }
        res = self._upload(payload)
        return PublishResult(
            video_id=res["video_id"],
            channel_id=channel.channel_id,
            url=res.get("url", f"https://youtu.be/{res['video_id']}"),
            privacy_status=payload["privacy_status"],
        )
