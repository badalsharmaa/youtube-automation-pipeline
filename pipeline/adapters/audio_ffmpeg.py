"""FFmpeg audio mastering adapter (48kHz AAC-LC, sidechain ducking, -14 LUFS, SFX)."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

_SFX_DIR = Path(__file__).resolve().parent.parent / "assets" / "sfx"


def resolve_sfx_path(cue: str | None) -> Path | None:
    """Resolve a named SFX cue ('sub_drop', 'whoosh', 'ui_pop') or file path."""
    if not cue:
        return None
    direct = Path(cue)
    if direct.exists():
        return direct
    library_hit = _SFX_DIR / (cue if cue.endswith(".wav") else f"{cue}.wav")
    return library_hit if library_hit.exists() else None


class FFmpegMasterAdapter:
    """Masters video audio to YouTube broadcast standards via ffmpeg."""

    def __init__(
        self,
        target_lufs: float = -14.0,
        true_peak_dbtp: float = -1.5,
        music_lufs: float = -27.0,
    ) -> None:
        self._target_lufs = target_lufs
        self._true_peak = true_peak_dbtp
        self._music_lufs = music_lufs

    def master_audio(
        self,
        video_path: Path,
        music_path: Path | None,
        sfx_cues: tuple[tuple[float, str], ...],
        out_path: Path,
    ) -> Path:
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            raise RuntimeError("ffmpeg is required for audio mastering.")

        out_path.parent.mkdir(parents=True, exist_ok=True)
        has_music = music_path is not None and music_path.exists()

        valid_sfx: list[tuple[float, Path]] = []
        for ts, cue in sfx_cues:
            resolved = resolve_sfx_path(cue)
            if resolved is not None:
                valid_sfx.append((ts, resolved))

        if not has_music and not valid_sfx:
            cmd = [
                ffmpeg,
                "-y",
                "-i",
                str(video_path),
                "-c:v",
                "copy",
                "-af",
                f"aresample=48000,loudnorm=I={self._target_lufs}:TP={self._true_peak}:LRA=11",
                "-c:a",
                "aac",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-b:a",
                "256k",
                str(out_path),
            ]
            subprocess.run(cmd, check=True, capture_output=True, text=True)
            return out_path

        cmd = [ffmpeg, "-y", "-i", str(video_path)]
        if has_music and music_path is not None:
            filter_parts: list[str] = [
                "[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[voice_mix][voice_sc]"
            ]
        else:
            filter_parts = [
                "[0:a]aresample=48000,aformat=channel_layouts=stereo[voice_mix]"
            ]
        mix_labels: list[str] = ["[voice_mix]"]
        input_idx = 1

        if has_music and music_path is not None:
            cmd.extend(["-stream_loop", "-1", "-i", str(music_path)])
            filter_parts.append(
                f"[{input_idx}:a]aresample=48000,aformat=channel_layouts=stereo,"
                f"loudnorm=I={self._music_lufs}:TP=-3.0:LRA=11[music_raw];"
                f"[music_raw][voice_sc]sidechaincompress=threshold=0.02:ratio=4:attack=40:release=350[music_ducked]"
            )
            mix_labels.append("[music_ducked]")
            input_idx += 1

        for ts_sec, sfx_path in valid_sfx:
            cmd.extend(["-i", str(sfx_path)])
            delay_ms = max(0, int(round(ts_sec * 1000)))
            lbl = f"sfx{input_idx}"
            filter_parts.append(
                f"[{input_idx}:a]aresample=48000,aformat=channel_layouts=stereo,"
                f"volume=0.55,adelay={delay_ms}|{delay_ms}[{lbl}]"
            )
            mix_labels.append(f"[{lbl}]")
            input_idx += 1

        n_inputs = len(mix_labels)
        filter_parts.append(
            f"{''.join(mix_labels)}amix=inputs={n_inputs}:duration=first:normalize=0,"
            f"loudnorm=I={self._target_lufs}:TP={self._true_peak}:LRA=11[outa]"
        )

        cmd.extend(
            [
                "-filter_complex",
                ";".join(filter_parts),
                "-map",
                "0:v",
                "-map",
                "[outa]",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-b:a",
                "256k",
                "-shortest",
                str(out_path),
            ]
        )
        subprocess.run(cmd, check=True, capture_output=True, text=True)

        # Export isolated 48kHz WAV stems (D-M-E) for studio-grade re-balancing & dubbing
        stems_dir = out_path.parent / "stems"
        stems_dir.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-i",
                str(video_path),
                "-vn",
                "-af",
                f"aresample=48000,aformat=channel_layouts=stereo,loudnorm=I={self._target_lufs}:TP={self._true_peak}:LRA=11",
                "-c:a",
                "pcm_s16le",
                str(stems_dir / "dialogue.wav"),
            ],
            check=True,
            capture_output=True,
        )
        if has_music and music_path is not None:
            subprocess.run(
                [
                    ffmpeg,
                    "-y",
                    "-i",
                    str(music_path),
                    "-af",
                    f"aresample=48000,aformat=channel_layouts=stereo,loudnorm=I={self._music_lufs}:TP=-3.0:LRA=11",
                    "-c:a",
                    "pcm_s16le",
                    str(stems_dir / "music.wav"),
                ],
                check=True,
                capture_output=True,
            )

        return out_path


def export_mobile_preview(mastered_path: Path, out_path: Path) -> Path:
    """Transcode a Rec.709 fast-start mobile MP4 deliverable from the master."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required to export mobile preview.")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-i",
            str(mastered_path),
            "-c:v",
            "libx264",
            "-crf",
            "23",
            "-preset",
            "fast",
            "-pix_fmt",
            "yuv420p",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-movflags",
            "+faststart",
            "-c:a",
            "copy",
            str(out_path),
        ],
        check=True,
        capture_output=True,
    )
    return out_path
