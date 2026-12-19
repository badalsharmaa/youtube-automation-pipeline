"""Local CPU TTS adapter using Piper TTS (with espeak-ng/sine fallback if model absent)."""

from __future__ import annotations

import shutil
import subprocess
import wave
from pathlib import Path

from pipeline.core.domain.models import AudioResult


def _wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
        return frames / float(rate) if rate else 0.0


def trim_wav_silence(wav_path: Path) -> Path:
    """Trim leading/trailing dead air from synthesized TTS WAV via ffmpeg."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not wav_path.exists():
        return wav_path
    trimmed = wav_path.with_stem(f"{wav_path.stem}_trim")
    af = (
        "silenceremove=start_periods=1:start_threshold=-45dB:detection=peak,"
        "areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB:detection=peak,"
        "areverse"
    )
    proc = subprocess.run(
        [ffmpeg, "-y", "-i", str(wav_path), "-af", af, str(trimmed)],
        capture_output=True,
    )
    if proc.returncode == 0 and trimmed.exists() and _wav_duration(trimmed) >= 0.2:
        trimmed.replace(wav_path)
    else:
        trimmed.unlink(missing_ok=True)
    return wav_path


class LocalPiperTTSAdapter:
    """Synthesizes speech locally via Piper TTS or espeak-ng fallback."""

    def __init__(self, default_model_path: Path | None = None) -> None:
        self._default_model = default_model_path or (
            Path(__file__).resolve().parent.parent / "models" / "en_US-lessac-medium.onnx"
        )
        self._voice_cache: dict[Path, object] = {}

    def synthesize(self, text: str, voice_cfg: dict, out_path: Path) -> AudioResult:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        model_path = Path(voice_cfg["model_path"]) if "model_path" in voice_cfg else self._default_model

        # Try Python piper_tts API if model_path is provided
        if model_path and model_path.exists():
            try:
                from piper_tts import PiperVoice  # type: ignore
                from piper_tts.config import SynthesisConfig  # type: ignore

                voice = self._voice_cache.get(model_path)
                if voice is None:
                    voice = PiperVoice.load(str(model_path))
                    self._voice_cache[model_path] = voice
                syn_cfg = SynthesisConfig(
                    length_scale=float(voice_cfg.get("length_scale", 0.90)),
                    volume=float(voice_cfg.get("volume", 1.0)),
                )
                with wave.open(str(out_path), "wb") as wav_file:
                    voice.synthesize_wav(text, wav_file, syn_config=syn_cfg)  # type: ignore[attr-defined]
                trim_wav_silence(out_path)
                return AudioResult(audio_path=out_path, duration_sec=_wav_duration(out_path))
            except ImportError:
                pass

        piper_bin = shutil.which("piper")
        if piper_bin and model_path and model_path.exists():
            cmd = [piper_bin, "--model", str(model_path), "--output_file", str(out_path)]
            if "length_scale" in voice_cfg:
                cmd.extend(["--length_scale", str(voice_cfg["length_scale"])])
            subprocess.run(cmd, input=text.encode("utf-8"), check=True)
            return AudioResult(audio_path=out_path, duration_sec=_wav_duration(out_path))

        # Lightweight local fallback via espeak-ng if installed
        espeak = shutil.which("espeak-ng") or shutil.which("espeak")
        if espeak:
            speed = str(voice_cfg.get("wpm", 165))
            subprocess.run(
                [espeak, "-s", speed, "-w", str(out_path), text],
                check=True,
            )
            return AudioResult(audio_path=out_path, duration_sec=_wav_duration(out_path))

        raise RuntimeError(
            "No local TTS engine available: provide a Piper .onnx model or install espeak-ng."
        )
