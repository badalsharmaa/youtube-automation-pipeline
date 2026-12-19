"""Neuro-attention, psychoacoustic, and channel isolation domain rules."""

from __future__ import annotations

from pipeline.core.domain.models import (
    AudioMetrics,
    ChannelProfile,
    QualityReport,
    RenderManifest,
    Scene,
)

# Psychoacoustic broadcast thresholds (04b-quality-and-neuro-qa.md)
TARGET_LUFS = -14.0
LUFS_TOLERANCE = 1.0
MAX_TRUE_PEAK_DBTP = -1.0
MUSIC_BED_MIN_LUFS = -30.0
MUSIC_BED_MAX_LUFS = -25.0
MAX_DEAD_AIR_SEC = 0.8

# Cognitive-attention & pacing thresholds
MAX_STATIC_SCENE_SEC = 5.0
FIRST_HOOK_WINDOW_SEC = 15.0
MAX_PATTERN_INTERRUPT_GAP_SEC = 30.0
MAX_OPEN_LOOP_GAP_SEC = 90.0


def validate_channel_isolation(
    channel: ChannelProfile,
    manifest_slug: str,
    authenticated_channel_id: str | None = None,
) -> list[str]:
    """Ensure strict channel isolation and prevent cross-channel uploads."""
    violations: list[str] = []
    if channel.slug != manifest_slug:
        violations.append(
            f"Channel mismatch: manifest is for '{manifest_slug}', expected '{channel.slug}'."
        )
    if (
        authenticated_channel_id is not None
        and channel.channel_id != authenticated_channel_id
    ):
        violations.append(
            f"Authenticated channel_id '{authenticated_channel_id}' does not match "
            f"configured '{channel.channel_id}' for '{channel.slug}'."
        )
    return violations


def validate_audio_metrics(metrics: AudioMetrics) -> list[str]:
    """Validate integrated loudness, true peak, music bed separation, and dead air."""
    violations: list[str] = []

    if abs(metrics.integrated_lufs - TARGET_LUFS) > LUFS_TOLERANCE:
        violations.append(
            f"Integrated loudness {metrics.integrated_lufs:.2f} LUFS is outside "
            f"{TARGET_LUFS:.1f} ± {LUFS_TOLERANCE:.1f} LUFS."
        )

    if metrics.true_peak_dbtp > MAX_TRUE_PEAK_DBTP:
        violations.append(
            f"True peak {metrics.true_peak_dbtp:.2f} dBTP exceeds max {MAX_TRUE_PEAK_DBTP:.1f} dBTP."
        )

    if metrics.music_bed_lufs is not None:
        if not (MUSIC_BED_MIN_LUFS <= metrics.music_bed_lufs <= MUSIC_BED_MAX_LUFS):
            violations.append(
                f"Music bed {metrics.music_bed_lufs:.2f} LUFS is outside "
                f"[{MUSIC_BED_MIN_LUFS:.1f}, {MUSIC_BED_MAX_LUFS:.1f}] LUFS."
            )

    for start_sec, end_sec in metrics.silence_gaps_sec:
        gap = end_sec - start_sec
        if gap > MAX_DEAD_AIR_SEC:
            violations.append(
                f"Dead air of {gap:.2f}s detected at {start_sec:.2f}s-{end_sec:.2f}s "
                f"(max {MAX_DEAD_AIR_SEC:.1f}s)."
            )

    return violations


def validate_visual_pacing(
    scenes: tuple[Scene, ...],
    total_duration_sec: float,
    open_loop_timestamps: tuple[float, ...] = (),
) -> list[str]:
    """Validate static-frame cap, pattern interrupts, and open-loop cadence."""
    violations: list[str] = []
    if not scenes:
        return ["Render manifest contains no scenes."]

    for scene in scenes:
        if scene.duration_sec > MAX_STATIC_SCENE_SEC:
            violations.append(
                f"Scene '{scene.scene_id}' duration {scene.duration_sec:.2f}s exceeds "
                f"max {MAX_STATIC_SCENE_SEC:.1f}s static/scene cap."
            )

    # Check pattern interrupt cadence for videos longer than 30s
    if total_duration_sec > MAX_PATTERN_INTERRUPT_GAP_SEC:
        interrupt_times = [0.0] + [
            s.start_sec for s in scenes if s.is_pattern_interrupt
        ] + [total_duration_sec]
        for prev_t, next_t in zip(interrupt_times, interrupt_times[1:]):
            if next_t - prev_t > MAX_PATTERN_INTERRUPT_GAP_SEC:
                violations.append(
                    f"No pattern interrupt between {prev_t:.1f}s and {next_t:.1f}s "
                    f"(max gap {MAX_PATTERN_INTERRUPT_GAP_SEC:.1f}s)."
                )

    # Check open-loop cadence for long-form videos (>90s)
    if total_duration_sec > MAX_OPEN_LOOP_GAP_SEC:
        loop_times = [0.0] + sorted(open_loop_timestamps) + [total_duration_sec]
        for prev_t, next_t in zip(loop_times, loop_times[1:]):
            if next_t - prev_t > MAX_OPEN_LOOP_GAP_SEC:
                violations.append(
                    f"No open loop between {prev_t:.1f}s and {next_t:.1f}s "
                    f"(max gap {MAX_OPEN_LOOP_GAP_SEC:.1f}s)."
                )

    return violations


def validate_neuro_qa(
    manifest: RenderManifest,
    metrics: AudioMetrics,
) -> QualityReport:
    """Run all audio and visual Neuro-QA checks and return a QualityReport."""
    violations = validate_audio_metrics(metrics) + validate_visual_pacing(
        manifest.scenes,
        manifest.total_duration_sec,
        manifest.open_loop_timestamps,
    )
    return QualityReport(
        passed=len(violations) == 0,
        violations=tuple(violations),
        metrics=metrics,
    )
