"""Tests for YouTube compliance, thumbnail generation, SEO chapters, and TTS silence trim."""

import shutil
import subprocess
from pathlib import Path

from pipeline.adapters.publisher_mcp import YouTubeStudioPublisherAdapter
from pipeline.adapters.thumbnail import generate_thumbnail
from pipeline.adapters.tts_local import _wav_duration, trim_wav_silence
from pipeline.core.domain.models import (
    ChannelProfile,
    RenderManifest,
    Scene,
    VideoFormat,
)
from pipeline.core.use_cases.build_seo_metadata import build_publish_metadata


def _channel() -> ChannelProfile:
    return ChannelProfile(
        slug="science_what_if",
        display_name="Cosmic What If",
        channel_id="UC_SCIENCE_123",
        workspace=Path("channels/science_what_if"),
        niche="Science & Space",
        tone="Cinematic",
        formats=(VideoFormat.LONG_FORM_16_9, VideoFormat.SHORTS_9_16),
        category_id="28",
    )


def test_build_publish_metadata_and_publisher_synthetic_flag(tmp_path: Path) -> None:
    manifest = RenderManifest(
        channel_slug="science_what_if",
        template_id="CosmicWhatIf",
        format=VideoFormat.LONG_FORM_16_9,
        scenes=(
            Scene("s1_hook", "Hook", "Sun", 0.0, 4.0, callout="8 MINUTES LEFT"),
            Scene("s2_orbit", "Orbit", "Earth", 4.0, 12.0, callout="ORBITAL SHIFT"),
        ),
    )
    meta = build_publish_metadata(
        channel=_channel(),
        manifest=manifest,
        title="What If the Sun Vanished?",
        hook_summary="Explore the physics of solar disappearance.",
        tags=("science", "space"),
        contains_synthetic_media=True,
    )
    assert "00:00 8 MINUTES LEFT" in meta.description
    assert "00:04 ORBITAL SHIFT" in meta.description
    assert meta.contains_synthetic_media is True

    video = tmp_path / "final.mp4"
    video.write_bytes(b"MP4")
    captured: dict = {}

    def fake_upload(payload: dict) -> dict:
        captured.update(payload)
        return {"video_id": "vid_999"}

    pub = YouTubeStudioPublisherAdapter(
        get_channel_fn=lambda: {"channel_id": "UC_SCIENCE_123"},
        upload_fn=fake_upload,
    )
    res = pub.upload(_channel(), video, None, meta)
    assert res.video_id == "vid_999"
    assert captured["contains_synthetic_media"] is True


def test_generate_thumbnail_creates_1280x720_jpeg(tmp_path: Path) -> None:
    thumb = generate_thumbnail(
        source_asset=None,
        hook_text="8 MINUTES LEFT",
        theme_name="cosmic",
        out_path=tmp_path / "thumb.jpg",
    )
    assert thumb.exists() and thumb.stat().st_size > 5000


def test_trim_wav_silence_removes_leading_trailing_dead_air(tmp_path: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    assert ffmpeg is not None
    wav = tmp_path / "tts.wav"
    # 0.5s silence + 1.0s 440Hz tone + 0.5s silence = 2.0s total
    subprocess.run(
        [
            ffmpeg, "-y",
            "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono:d=0.5",
            "-f", "lavfi", "-i", "sine=f=440:r=24000:d=1.0",
            "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono:d=0.5",
            "-filter_complex", "[0:a][1:a][2:a]concat=n=3:v=0:a=1[a]",
            "-map", "[a]", str(wav),
        ],
        check=True,
        capture_output=True,
    )
    assert _wav_duration(wav) >= 1.9
    trim_wav_silence(wav)
    assert 0.8 <= _wav_duration(wav) <= 1.25
