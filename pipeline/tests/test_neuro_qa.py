"""Integration-style unit tests for run_neuro_qa and produce_video use cases."""

from pathlib import Path

import pytest

from pipeline.core.domain.models import (
    AudioMetrics,
    AudioResult,
    ChannelProfile,
    RenderManifest,
    Scene,
    Script,
    VideoFormat,
    WordTimestamp,
)
from pipeline.core.use_cases.produce_video import produce_video
from pipeline.core.use_cases.run_neuro_qa import run_neuro_qa


class FakeTTS:
    def synthesize(self, text: str, voice_cfg: dict, out_path: Path) -> AudioResult:
        out_path.write_bytes(b"WAV")
        return AudioResult(audio_path=out_path, duration_sec=3.0)


class FakeCaptions:
    def align(self, audio_path: Path) -> list[WordTimestamp]:
        return [WordTimestamp("What", 0.0, 0.3), WordTimestamp("if", 0.3, 0.6)]


class FakeVisuals:
    def generate_scene(self, prompt: str, aspect: VideoFormat, out_path: Path) -> Path:
        out_path.write_bytes(b"PNG")
        return out_path


class FakeRenderer:
    def render(self, manifest: RenderManifest, template_id: str) -> Path:
        assert manifest.output_path is not None
        manifest.output_path.write_bytes(b"RAW_MP4")
        return manifest.output_path


class FakeMaster:
    def master_audio(
        self,
        video_path: Path,
        music_path: Path | None,
        sfx_cues: tuple[tuple[float, str], ...],
        out_path: Path,
    ) -> Path:
        out_path.write_bytes(b"MASTER_MP4")
        return out_path


class FakeQAInspector:
    def __init__(self, metrics: AudioMetrics) -> None:
        self._metrics = metrics

    def inspect_audio(self, video_path: Path) -> AudioMetrics:
        return self._metrics


def _channel() -> ChannelProfile:
    return ChannelProfile(
        slug="science_what_if",
        display_name="Cosmic What If",
        channel_id="UC_SCIENCE_123",
        workspace=Path("channels/science_what_if"),
        niche="Science",
        tone="Cinematic",
        formats=(VideoFormat.SHORTS_9_16,),
        category_id="28",
    )


def test_run_neuro_qa_passes_clean_short() -> None:
    manifest = RenderManifest(
        channel_slug="science_what_if",
        template_id="CosmicWhatIf",
        format=VideoFormat.SHORTS_9_16,
        scenes=(
            Scene("s1", "Hook", "Earth", 0.0, 4.0, is_pattern_interrupt=True),
            Scene("s2", "Body", "Magnetosphere", 4.0, 8.0),
        ),
    )
    inspector = FakeQAInspector(
        AudioMetrics(integrated_lufs=-14.0, true_peak_dbtp=-1.2, music_bed_lufs=-28.0)
    )
    report = run_neuro_qa(manifest, Path("dummy.mp4"), inspector)
    assert report.passed is True
    assert report.violations == ()


def test_produce_video_orchestrates_end_to_end(tmp_path: Path) -> None:
    script = Script(
        channel_slug="science_what_if",
        title="Magnetic Flip",
        format=VideoFormat.SHORTS_9_16,
        scenes=(
            Scene("s1", "What if Earth flipped?", "Earth", 0.0, 4.0, sfx_cue="whoosh"),
            Scene("s2", "Compasses go wild.", "Compass", 4.0, 8.0, is_pattern_interrupt=True),
        ),
    )
    final_path, report = produce_video(
        channel=_channel(),
        script=script,
        template_id="CosmicWhatIf",
        work_dir=tmp_path / "build",
        tts=FakeTTS(),
        captions=FakeCaptions(),
        visuals=FakeVisuals(),
        renderer=FakeRenderer(),
        master=FakeMaster(),
        qa_inspector=FakeQAInspector(
            AudioMetrics(integrated_lufs=-14.0, true_peak_dbtp=-1.5)
        ),
    )
    assert final_path.exists()
    assert report.passed is True


def test_produce_video_rejects_wrong_channel(tmp_path: Path) -> None:
    script = Script(
        channel_slug="wealth_history_untold",
        title="Wrong channel",
        format=VideoFormat.SHORTS_9_16,
        scenes=(),
    )
    with pytest.raises(ValueError, match="Channel mismatch"):
        produce_video(
            channel=_channel(),
            script=script,
            template_id="CosmicWhatIf",
            work_dir=tmp_path / "build",
            tts=FakeTTS(),
            captions=FakeCaptions(),
            visuals=FakeVisuals(),
            renderer=FakeRenderer(),
            master=FakeMaster(),
            qa_inspector=FakeQAInspector(AudioMetrics(-14.0, -1.5)),
        )
