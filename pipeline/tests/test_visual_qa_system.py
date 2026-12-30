"""Tests for the Design System tokens and Pre/Post Visual Correction System."""

import shutil
import subprocess
from pathlib import Path

from pipeline.adapters.qa_visual import (
    FFmpegVisualQAInspector,
    parse_blackdetect_output,
)
from pipeline.core.domain.design_tokens import SAFE_ZONES, get_theme


def test_design_tokens_themes_and_safe_zones() -> None:
    cosmic = get_theme("cosmic")
    untold = get_theme("untold")
    assert cosmic.accent_hex == "#38BDF8"
    assert untold.accent_hex == "#D4AF37"
    assert SAFE_ZONES.shorts_top_margin_px == 380
    assert SAFE_ZONES.min_pan_scale >= 1.08


def test_parse_blackdetect_output() -> None:
    stderr = "[blackdetect @ 0x1] black_start:0 black_end:1.45 black_duration:1.45\n"
    assert parse_blackdetect_output(stderr) == [(0.0, 1.45)]


def test_pre_render_auto_trims_black_intro_and_post_render_validates(tmp_path: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    assert ffmpeg is not None

    # Create a 4s clip with 1.2s black intro followed by 2.8s bright blue frames
    clip = tmp_path / "nasa_with_intro.mp4"
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-f",
            "lavfi",
            "-i",
            "color=c=black:s=320x240:d=1.2",
            "-f",
            "lavfi",
            "-i",
            "testsrc=s=320x240:d=2.8",
            "-filter_complex",
            "[0:v][1:v]concat=n=2:v=1:a=0[v]",
            "-map",
            "[v]",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            str(clip),
        ],
        check=True,
        capture_output=True,
    )

    qa = FFmpegVisualQAInspector()
    # Pre-render gate should auto-trim the 1.2s black intro
    healed = qa.verify_and_fix_scene_asset(clip, min_duration_sec=2.0)
    assert healed.exists()

    # Post-render gate should now pass with 0 black segments
    violations = qa.inspect_rendered_video(healed, expected_width=320, expected_height=240)
    assert violations == []


def test_visual_qa_rejects_bright_white_slide_and_flat_card(tmp_path: Path) -> None:
    import pytest

    ffmpeg = shutil.which("ffmpeg")
    assert ffmpeg, "ffmpeg required"

    white_vid = tmp_path / "white_slide.mp4"
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-f",
            "lavfi",
            "-i",
            "color=c=white:s=320x240:d=2",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            str(white_vid),
        ],
        check=True,
        capture_output=True,
    )
    qa = FFmpegVisualQAInspector()
    with pytest.raises(ValueError, match="bright-white|flat/blank"):
        qa.verify_and_fix_scene_asset(white_vid, min_duration_sec=2.0)

    flat_vid = tmp_path / "flat_card.mp4"
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-f",
            "lavfi",
            "-i",
            "color=c=#334455:s=320x240:d=2",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            str(flat_vid),
        ],
        check=True,
        capture_output=True,
    )
    with pytest.raises(ValueError, match="flat/blank"):
        qa.verify_and_fix_scene_asset(flat_vid, min_duration_sec=2.0)
