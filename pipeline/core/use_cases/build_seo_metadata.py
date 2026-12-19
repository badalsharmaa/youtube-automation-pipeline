"""Use case: Auto-generate YouTube chapters and SEO-compliant PublishMetadata."""

from __future__ import annotations

from pipeline.core.domain.models import (
    ChannelProfile,
    PublishMetadata,
    RenderManifest,
)


def format_timestamp(seconds: float) -> str:
    """Format seconds into YouTube chapter timestamp (MM:SS or H:MM:SS)."""
    total = max(0, int(round(seconds)))
    hrs, rem = divmod(total, 3600)
    mins, secs = divmod(rem, 60)
    if hrs > 0:
        return f"{hrs}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


def build_chapters(manifest: RenderManifest) -> tuple[str, ...]:
    """Generate YouTube chapter lines starting strictly at 00:00."""
    chapters: list[str] = []
    for idx, scene in enumerate(manifest.scenes):
        ts = "00:00" if idx == 0 else format_timestamp(scene.start_sec)
        label = scene.callout or scene.scene_id.replace("_", " ").title()
        chapters.append(f"{ts} {label}")
    return tuple(chapters)


def build_publish_metadata(
    channel: ChannelProfile,
    manifest: RenderManifest,
    title: str,
    hook_summary: str,
    tags: tuple[str, ...] = (),
    contains_synthetic_media: bool = False,
) -> PublishMetadata:
    """Build structured YouTube description with hook summary and auto-chapters."""
    chapters = build_chapters(manifest)
    desc_parts = [hook_summary.strip()]
    if chapters:
        desc_parts.append("Chapters:\n" + "\n".join(chapters))
    desc_parts.append(f"Channel: {channel.display_name} — {channel.niche}")

    return PublishMetadata(
        title=title.strip()[:100],
        description="\n\n".join(desc_parts),
        tags=tags,
        privacy_status=channel.privacy_status,
        category_id=channel.category_id,
        contains_synthetic_media=contains_synthetic_media,
    )
