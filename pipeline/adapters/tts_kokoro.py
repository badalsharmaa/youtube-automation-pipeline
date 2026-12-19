"""Local CPU TTS adapter using Kokoro-82M (kokoro-onnx) with Piper fallback."""

from __future__ import annotations

import wave
from pathlib import Path

from pipeline.adapters.tts_local import LocalPiperTTSAdapter, trim_wav_silence
from pipeline.core.domain.models import AudioResult

_MODELS_DIR = Path(__file__).resolve().parent.parent / "models"


def _wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
        return frames / float(rate) if rate else 0.0


class KokoroTTSAdapter:
    """Human-grade local CPU narration via Kokoro-82M ONNX."""

    def __init__(
        self,
        model_path: Path | None = None,
        voices_path: Path | None = None,
        default_voice: str = "am_michael",
    ) -> None:
        self._model_path = model_path or (_MODELS_DIR / "kokoro-v1.0.int8.onnx")
        self._voices_path = voices_path or (_MODELS_DIR / "voices-v1.0.bin")
        self._default_voice = default_voice
        self._engine = None
        self._piper_fallback = LocalPiperTTSAdapter()

    def _get_engine(self):
        if self._engine is None:
            from kokoro_onnx import Kokoro  # type: ignore

            self._engine = Kokoro(str(self._model_path), str(self._voices_path))
        return self._engine

    def synthesize(self, text: str, voice_cfg: dict, out_path: Path) -> AudioResult:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        if not (self._model_path.exists() and self._voices_path.exists()):
            return self._piper_fallback.synthesize(text, voice_cfg, out_path)

        try:
            import soundfile as sf  # type: ignore

            engine = self._get_engine()
            voice = str(voice_cfg.get("voice", self._default_voice))
            # Map Piper length_scale (<1 faster) to Kokoro speed (>1 faster) if provided
            if "speed" in voice_cfg:
                speed = float(voice_cfg["speed"])
            elif "length_scale" in voice_cfg:
                ls = float(voice_cfg["length_scale"])
                speed = round(1.0 / ls, 2) if ls > 0 else 1.0
            else:
                speed = 1.12

            samples, sample_rate = engine.create(
                text,
                voice=voice,
                speed=speed,
                lang=str(voice_cfg.get("lang", "en-us")),
            )
            sf.write(str(out_path), samples, sample_rate, subtype="PCM_16")
            trim_wav_silence(out_path)
            return AudioResult(audio_path=out_path, duration_sec=_wav_duration(out_path))
        except ImportError:
            return self._piper_fallback.synthesize(text, voice_cfg, out_path)
