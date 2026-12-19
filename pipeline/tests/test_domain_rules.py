"""Unit tests for domain models, channel isolation, and Neuro-QA rules."""

from pathlib import Path

from pipeline.core.domain.models import (
    AudioMetrics,
    ChannelProfile,
    Scene,
    VideoFormat,
)
from pipeline.core.domain.rules import (
    validate_audio_metrics,
    validate_channel_isolation,
    validate_visual_pacing,
)


def _sample_channel() -> ChannelProfile:
    return ChannelProfile(
        slug="science_what_if",
        display_name="Cosmic What If",
        channel_id="UC_SCIENCE_123",
        workspace=Path("channels/science_what_if"),
        niche="Science",
        tone="Cinematic",
        formats=(VideoFormat.LONG_FORM_16_9, VideoFormat.SHORTS_9_16),
        category_id="28",
    )


def test_video_format_resolutions() -> None:
    assert VideoFormat.LONG_FORM_16_9.resolution == (1920, 1080)
    assert VideoFormat.SHORTS_9_16.resolution == (1080, 1920)


def test_channel_isolation_passes_when_matching() -> None:
    ch = _sample_channel()
    assert validate_channel_isolation(ch, "science_what_if", "UC_SCIENCE_123") == []


def test_channel_isolation_blocks_mismatch() -> None:
    ch = _sample_channel()
    errors = validate_channel_isolation(ch, "wealth_history_untold", "UC_OTHER")
    assert len(errors) == 2


def test_audio_metrics_pass_within_broadcast_limits() -> None:
    metrics = AudioMetrics(
        integrated_lufs=-14.2,
        true_peak_dbtp=-1.1,
        music_bed_lufs=-27.0,
        silence_gaps_sec=((10.0, 10.4),),
    )
    assert validate_audio_metrics(metrics) == []


def test_audio_metrics_fail_on_loudness_peak_music_and_dead_air() -> None:
    metrics = AudioMetrics(
        integrated_lufs=-10.0,
        true_peak_dbtp=-0.2,
        music_bed_lufs=-18.0,
        silence_gaps_sec=((5.0, 6.2),),
    )
    violations = validate_audio_metrics(metrics)
    assert len(violations) == 4


def test_visual_pacing_blocks_static_scene_over_5s() -> None:
    scenes = (
        Scene("s1", "Hook", "Earth", 0.0, 4.0),
        Scene("s2", "Too long", "Sun", 4.0, 10.5),
    )
    violations = validate_visual_pacing(scenes, total_duration_sec=10.5)
    assert any("s2" in v and "5.0s" in v for v in violations)


def test_visual_pacing_requires_pattern_interrupt_every_30s() -> None:
    scenes = tuple(
        Scene(f"s{i}", "Text", "Visual", float(i * 4), float((i + 1) * 4))
        for i in range(9)  # 36s total, zero pattern interrupts
    )
    violations = validate_visual_pacing(scenes, total_duration_sec=36.0)
    assert any("pattern interrupt" in v for v in violations)
