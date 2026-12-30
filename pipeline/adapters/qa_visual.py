"""Pre-render & Post-render Visual/Frame Correction System via FFmpeg/FFprobe."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageStat

_BLACK_RE = re.compile(r"black_start:(\d+(?:\.\d+)?)\s+black_end:(\d+(?:\.\d+)?)")


def parse_blackdetect_output(stderr: str) -> list[tuple[float, float]]:
    """Parse (black_start, black_end) intervals from ffmpeg blackdetect stderr."""
    return [(float(m.group(1)), float(m.group(2))) for m in _BLACK_RE.finditer(stderr)]


def probe_video_stream(video_path: Path) -> dict:
    """Return width, height, codec_name, and duration_sec via ffprobe."""
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe is required for visual QA.")
    proc = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height,codec_name",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(video_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(proc.stdout)
    stream = data["streams"][0]
    return {
        "width": int(stream["width"]),
        "height": int(stream["height"]),
        "codec_name": stream["codec_name"],
        "duration_sec": float(data["format"]["duration"]),
    }


def detect_black_intervals(video_path: Path, min_dur: float = 0.25) -> list[tuple[float, float]]:
    """Detect black/blank intervals in a video using ffmpeg blackdetect."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required for blackdetect.")
    proc = subprocess.run(
        [
            ffmpeg,
            "-i",
            str(video_path),
            "-vf",
            f"blackdetect=d={min_dur}:pix_th=0.10",
            "-an",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    return parse_blackdetect_output(proc.stderr)


def probe_video_frame_luma(video_path: Path, timestamp_sec: float = 1.0) -> tuple[float, float]:
    """Sample a single video frame via ffmpeg and return (mean_luma, stddev_luma)."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required to sample video frames.")
    proc = subprocess.run(
        [
            ffmpeg,
            "-ss",
            f"{max(0.0, timestamp_sec):.2f}",
            "-i",
            str(video_path),
            "-vframes",
            "1",
            "-f",
            "image2pipe",
            "-vcodec",
            "png",
            "-",
        ],
        capture_output=True,
        check=True,
    )
    from io import BytesIO

    with Image.open(BytesIO(proc.stdout)) as img:
        stat = ImageStat.Stat(img.convert("L"))
        return float(stat.mean[0]), float(stat.stddev[0])


class FFmpegVisualQAInspector:
    """Pre-render asset auto-healer and post-render frame/spec validator."""

    def verify_and_fix_scene_asset(
        self, asset_path: Path, min_duration_sec: float
    ) -> Path:
        """Validate a scene asset and auto-trim black intros on video clips."""
        if str(asset_path).startswith("procedural_"):
            return asset_path
        if not asset_path.exists() or asset_path.stat().st_size == 0:
            raise FileNotFoundError(f"Scene asset missing or empty: {asset_path}")

        suffix = asset_path.suffix.lower()
        if suffix in {".png", ".jpg", ".jpeg"}:
            with Image.open(asset_path) as img:
                rgb = img.convert("RGB")
                mean_luma = sum(ImageStat.Stat(rgb).mean) / 3.0
                if mean_luma < 3.0:
                    raise ValueError(f"Image asset '{asset_path.name}' is near-black (luma={mean_luma:.1f}).")
            return asset_path

        if suffix in {".mp4", ".webm", ".mov"}:
            info = probe_video_stream(asset_path)
            blacks = detect_black_intervals(asset_path, min_dur=0.25)
            # Auto-heal black intro if enough usable footage remains after black_end
            if blacks and blacks[0][0] <= 0.5:
                trim_start = blacks[0][1] + 0.15
                if info["duration_sec"] - trim_start >= max(1.5, min_duration_sec * 0.6):
                    ffmpeg = shutil.which("ffmpeg")
                    if ffmpeg:
                        healed = asset_path.with_stem(f"{asset_path.stem}_healed")
                        subprocess.run(
                            [
                                ffmpeg,
                                "-y",
                                "-ss",
                                f"{trim_start:.2f}",
                                "-i",
                                str(asset_path),
                                "-c:v",
                                "copy",
                                "-an",
                                str(healed),
                            ],
                            check=True,
                            capture_output=True,
                        )
                        healed.replace(asset_path)

            # Frame-level quality gate: reject bright-white slides & flat title cards
            sample_ts = min(1.0, max(0.1, info["duration_sec"] * 0.3))
            mean_luma, stddev_luma = probe_video_frame_luma(asset_path, sample_ts)
            if mean_luma < 6.0:
                raise ValueError(
                    f"Video asset '{asset_path.name}' rejected: near-black clip (luma={mean_luma:.1f})."
                )
            if mean_luma > 215.0:
                raise ValueError(
                    f"Video asset '{asset_path.name}' rejected: bright-white slide/explainer (luma={mean_luma:.1f})."
                )
            if stddev_luma < 2.0:
                raise ValueError(
                    f"Video asset '{asset_path.name}' rejected: flat/blank card (stddev={stddev_luma:.1f})."
                )
            return asset_path

        return asset_path

    def inspect_rendered_video(
        self,
        video_path: Path,
        expected_width: int,
        expected_height: int,
    ) -> list[str]:
        """Post-render gate: verify resolution, codec, and absence of black segments."""
        violations: list[str] = []
        info = probe_video_stream(video_path)
        if info["width"] != expected_width or info["height"] != expected_height:
            violations.append(
                f"Resolution {info['width']}x{info['height']} does not match "
                f"expected {expected_width}x{expected_height}."
            )
        if info["codec_name"] != "h264":
            violations.append(f"Video codec '{info['codec_name']}' is not h264.")

        blacks = detect_black_intervals(video_path, min_dur=0.5)
        for b_start, b_end in blacks:
            violations.append(
                f"Black video segment detected at {b_start:.2f}s-{b_end:.2f}s."
            )
        return violations
