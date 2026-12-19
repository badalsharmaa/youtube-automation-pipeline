"""FFmpeg ebur128 & silencedetect QA inspector adapter."""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

from pipeline.core.domain.models import AudioMetrics

_EBUR_SUMMARY_I_RE = re.compile(r"Integrated loudness:\s*\n\s*I:\s*(-?\d+(?:\.\d+)?)\s*LUFS")
_EBUR_PEAK_RE = re.compile(r"True peak:\s*\n\s*Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS")
_SILENCE_START_RE = re.compile(r"silence_start:\s*(\d+(?:\.\d+)?)")
_SILENCE_END_RE = re.compile(r"silence_end:\s*(\d+(?:\.\d+)?)")


def parse_ebur128_output(stderr: str) -> tuple[float, float]:
    """Extract (integrated_lufs, true_peak_dbtp) from ffmpeg ebur128 stderr."""
    i_match = _EBUR_SUMMARY_I_RE.search(stderr)
    p_match = _EBUR_PEAK_RE.search(stderr)
    if not i_match:
        raise ValueError("Could not parse Integrated loudness from ffmpeg ebur128 output.")
    integrated_lufs = float(i_match.group(1))
    true_peak_dbtp = float(p_match.group(1)) if p_match else -1.0
    return integrated_lufs, true_peak_dbtp


def parse_silencedetect_output(stderr: str) -> tuple[tuple[float, float], ...]:
    """Extract (start_sec, end_sec) silence intervals from ffmpeg silencedetect stderr."""
    starts = [float(m.group(1)) for m in _SILENCE_START_RE.finditer(stderr)]
    ends = [float(m.group(1)) for m in _SILENCE_END_RE.finditer(stderr)]
    return tuple(zip(starts, ends))


class FFmpegQAInspector:
    """Inspects rendered video audio using ffmpeg ebur128 and silencedetect."""

    def __init__(self, silence_noise_db: float = -40.0, min_silence_sec: float = 0.8) -> None:
        self._noise_db = silence_noise_db
        self._min_silence = min_silence_sec

    def inspect_audio(self, video_path: Path) -> AudioMetrics:
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            raise RuntimeError("ffmpeg is required for QA inspection.")
        if not video_path.exists():
            raise FileNotFoundError(f"Video not found: {video_path}")

        af = (
            f"ebur128=peak=true,"
            f"silencedetect=noise={self._noise_db}dB:d={self._min_silence}"
        )
        proc = subprocess.run(
            [ffmpeg, "-i", str(video_path), "-af", af, "-f", "null", "-"],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0 and "Integrated loudness:" not in proc.stderr:
            raise RuntimeError(f"ffmpeg QA inspection failed: {proc.stderr[-400:]}")

        lufs, true_peak = parse_ebur128_output(proc.stderr)
        silences = parse_silencedetect_output(proc.stderr)
        return AudioMetrics(
            integrated_lufs=lufs,
            true_peak_dbtp=true_peak,
            silence_gaps_sec=silences,
        )
