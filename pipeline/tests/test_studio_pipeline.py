"""Unit and ffmpeg integration tests for studio proxy mode, D-M-E stems, and Rec.709 export."""

import shutil
import subprocess
from pathlib import Path

from pipeline.adapters.audio_ffmpeg import FFmpegMasterAdapter, export_mobile_preview
from pipeline.core.domain.models import RenderManifest, VideoFormat


def test_render_manifest_proxy_mode_scales_resolution_and_fps() -> None:
    short_proxy = RenderManifest(
        channel_slug="science_what_if",
        template_id="CosmicWhatIf",
        format=VideoFormat.SHORTS_9_16,
        scenes=(),
        proxy=True,
    )
    assert (short_proxy.width, short_proxy.height) == (540, 960)
    assert short_proxy.effective_fps == 15

    long_proxy = RenderManifest(
        channel_slug="science_what_if",
        template_id="CosmicWhatIf",
        format=VideoFormat.LONG_FORM_16_9,
        scenes=(),
        proxy=True,
    )
    assert (long_proxy.width, long_proxy.height) == (960, 540)
    assert long_proxy.effective_fps == 15


def test_master_exports_dme_stems_and_mobile_preview(tmp_path: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    assert ffmpeg is not None

    raw_mp4 = tmp_path / "raw.mp4"
    music_wav = tmp_path / "music.wav"
    mastered_mp4 = tmp_path / "final_mastered.mp4"
    mobile_mp4 = tmp_path / "mobile.mp4"

    subprocess.run(
        [
            ffmpeg, "-y",
            "-f", "lavfi", "-i", "color=c=blue:s=320x240:d=2",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
            "-c:v", "libx264", "-c:a", "aac", str(raw_mp4),
        ],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [
            ffmpeg, "-y",
            "-f", "lavfi", "-i", "sine=frequency=110:duration=2",
            "-ar", "48000", str(music_wav),
        ],
        check=True,
        capture_output=True,
    )

    out = FFmpegMasterAdapter().master_audio(raw_mp4, music_wav, (), mastered_mp4)
    assert out.exists()
    assert (tmp_path / "stems" / "dialogue.wav").exists()
    assert (tmp_path / "stems" / "music.wav").exists()

    mob = export_mobile_preview(out, mobile_mp4)
    assert mob.exists() and mob.stat().st_size > 1000
