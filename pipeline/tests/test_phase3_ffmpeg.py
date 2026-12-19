"""Unit and real-ffmpeg integration tests for Phase 3 audio mastering, QA, and CLI."""

import shutil
import subprocess
from pathlib import Path

from pipeline.adapters.audio_ffmpeg import FFmpegMasterAdapter
from pipeline.adapters.qa_ffmpeg import (
    FFmpegQAInspector,
    parse_ebur128_output,
    parse_silencedetect_output,
)
from pipeline.cli import load_channel_profile
from pipeline.core.domain.rules import validate_audio_metrics


def test_parse_ebur128_and_silencedetect() -> None:
    sample_stderr = """
[Parsed_silencedetect_1 @ 0x1] silence_start: 1.25
[Parsed_silencedetect_1 @ 0x1] silence_end: 2.35 | silence_duration: 1.10
[Parsed_ebur128_0 @ 0x2] Summary:
  Integrated loudness:
    I:         -14.3 LUFS
    Threshold: -24.5 LUFS
  True peak:
    Peak:      -1.2 dBFS
"""
    lufs, peak = parse_ebur128_output(sample_stderr)
    assert lufs == -14.3
    assert peak == -1.2
    assert parse_silencedetect_output(sample_stderr) == ((1.25, 2.35),)


def test_load_channel_profile_from_yaml() -> None:
    profile = load_channel_profile("science_what_if")
    assert profile.slug == "science_what_if"
    assert profile.display_name == "Cosmic What If"
    assert profile.category_id == "28"


def test_ffmpeg_master_and_qa_end_to_end(tmp_path: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    assert ffmpeg is not None

    raw_mp4 = tmp_path / "raw.mp4"
    mastered_mp4 = tmp_path / "mastered.mp4"

    # Generate a 2-second synthetic video with a loud sine wave (-5 dBFS)
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-f",
            "lavfi",
            "-i",
            "color=c=black:s=320x240:d=2",
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=440:duration=2",
            "-c:v",
            "libx264",
            "-c:a",
            "aac",
            str(raw_mp4),
        ],
        check=True,
        capture_output=True,
    )

    master = FFmpegMasterAdapter(target_lufs=-14.0, true_peak_dbtp=-1.0)
    out = master.master_audio(raw_mp4, None, (), mastered_mp4)
    assert out.exists()

    inspector = FFmpegQAInspector()
    metrics = inspector.inspect_audio(out)
    assert -15.5 <= metrics.integrated_lufs <= -12.5
    assert metrics.true_peak_dbtp <= -0.9
    assert validate_audio_metrics(metrics) == []
