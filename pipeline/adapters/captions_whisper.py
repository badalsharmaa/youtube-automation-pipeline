"""Word-level caption alignment adapter using faster-whisper."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import numpy as np

from pipeline.core.domain.models import WordTimestamp


def _load_audio_16k(audio_path: Path) -> np.ndarray:
    """Decode any audio file to mono 16kHz float32 numpy array via ffmpeg."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required to decode audio for Whisper.")
    proc = subprocess.run(
        [
            ffmpeg,
            "-nostdin",
            "-i",
            str(audio_path),
            "-f",
            "f32le",
            "-ac",
            "1",
            "-acodec",
            "pcm_f32le",
            "-ar",
            "16000",
            "-",
        ],
        capture_output=True,
        check=True,
    )
    return np.frombuffer(proc.stdout, dtype=np.float32)


def merge_punctuation_tokens(words: list[WordTimestamp]) -> list[WordTimestamp]:
    """Merge leading-punctuation, hyphenated, or numeric suffix tokens (e.g. '780' + ',000', 'super' + '-ocean')."""
    merged: list[WordTimestamp] = []
    for wt in words:
        if merged and wt.word and (
            wt.word[0] in {",", ".", "%", "'", "’", ":", ";", "!", "?", "-", "–", "—"}
            or merged[-1].word.endswith(("-", "–", "—"))
        ):
            prev = merged[-1]
            merged[-1] = WordTimestamp(
                word=f"{prev.word}{wt.word}",
                start_sec=prev.start_sec,
                end_sec=max(prev.end_sec, wt.end_sec),
            )
        else:
            merged.append(wt)
    return merged


class FasterWhisperCaptionAdapter:
    """Aligns speech audio to word-level timestamps using faster-whisper."""

    def __init__(
        self,
        model_size: str = "base.en",
        device: str = "cpu",
        compute_type: str = "int8",
    ) -> None:
        self._model_size = model_size
        self._device = device
        self._compute_type = compute_type
        self._model = None

    def _get_model(self):
        if self._model is None:
            from faster_whisper import WhisperModel  # type: ignore

            self._model = WhisperModel(
                self._model_size,
                device=self._device,
                compute_type=self._compute_type,
            )
        return self._model

    def align(self, audio_path: Path, prompt: str | None = None) -> list[WordTimestamp]:
        model = self._get_model()
        audio_array = _load_audio_16k(audio_path)
        kwargs: dict = {"word_timestamps": True}
        if prompt:
            kwargs["initial_prompt"] = prompt
        segments, _ = model.transcribe(audio_array, **kwargs)
        words: list[WordTimestamp] = []
        for segment in segments:
            for w in segment.words or []:
                token = w.word.strip()
                if token:
                    words.append(
                        WordTimestamp(
                            word=token,
                            start_sec=float(w.start),
                            end_sec=float(w.end),
                        )
                    )
        return merge_punctuation_tokens(words)
