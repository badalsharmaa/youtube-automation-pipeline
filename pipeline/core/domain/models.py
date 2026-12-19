"""Core domain models for the multi-channel YouTube automation pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path


class VideoFormat(str, Enum):
    """Supported video aspect formats."""

    LONG_FORM_16_9 = "16:9"
    SHORTS_9_16 = "9:16"

    @property
    def resolution(self) -> tuple[int, int]:
        if self is VideoFormat.SHORTS_9_16:
            return (1080, 1920)
        return (1920, 1080)


@dataclass(frozen=True)
class ChannelProfile:
    """Isolated configuration for a single YouTube channel."""

    slug: str
    display_name: str
    channel_id: str
    workspace: Path
    niche: str
    tone: str
    formats: tuple[VideoFormat, ...]
    category_id: str
    privacy_status: str = "unlisted"
    default_language: str = "en"
    token_file: Path | None = None


@dataclass(frozen=True)
class TopicBrief:
    """Input brief for a video topic."""

    channel_slug: str
    title: str
    hook: str
    target_format: VideoFormat
    key_points: tuple[str, ...] = ()


@dataclass(frozen=True)
class WordTimestamp:
    """Word-level alignment timestamp for animated captions."""

    word: str
    start_sec: float
    end_sec: float


@dataclass(frozen=True)
class Scene:
    """Single visual + narration unit in a script or render manifest."""

    scene_id: str
    narration_text: str
    visual_prompt: str
    start_sec: float
    end_sec: float
    motion_type: str = "ken_burns"
    sfx_cue: str | None = None
    callout: str | None = None
    is_pattern_interrupt: bool = False
    asset_path: Path | None = None
    audio_path: Path | None = None

    @property
    def duration_sec(self) -> float:
        return max(0.0, self.end_sec - self.start_sec)


@dataclass(frozen=True)
class Script:
    """Structured video script scoped to one channel."""

    channel_slug: str
    title: str
    format: VideoFormat
    scenes: tuple[Scene, ...]
    open_loop_timestamps: tuple[float, ...] = ()

    @property
    def total_duration_sec(self) -> float:
        if not self.scenes:
            return 0.0
        return max(scene.end_sec for scene in self.scenes)


@dataclass(frozen=True)
class RenderManifest:
    """Complete input manifest passed to the video renderer."""

    channel_slug: str
    template_id: str
    format: VideoFormat
    scenes: tuple[Scene, ...]
    word_timestamps: tuple[WordTimestamp, ...] = ()
    open_loop_timestamps: tuple[float, ...] = ()
    fps: int = 30
    proxy: bool = False
    music_path: Path | None = None
    output_path: Path | None = None

    @property
    def width(self) -> int:
        base_w = self.format.resolution[0]
        return base_w // 2 if self.proxy else base_w

    @property
    def height(self) -> int:
        base_h = self.format.resolution[1]
        return base_h // 2 if self.proxy else base_h

    @property
    def effective_fps(self) -> int:
        return 15 if self.proxy else self.fps

    @property
    def total_duration_sec(self) -> float:
        if not self.scenes:
            return 0.0
        return max(scene.end_sec for scene in self.scenes)


@dataclass(frozen=True)
class AudioMetrics:
    """Measured psychoacoustic metrics from ffmpeg ebur128 / silencedetect."""

    integrated_lufs: float
    true_peak_dbtp: float
    music_bed_lufs: float | None = None
    silence_gaps_sec: tuple[tuple[float, float], ...] = ()


@dataclass(frozen=True)
class QualityReport:
    """Result of the Neuro-QA & broadcast validation gate."""

    passed: bool
    violations: tuple[str, ...]
    metrics: AudioMetrics


@dataclass(frozen=True)
class AudioResult:
    """Result returned by a TTS synthesis port."""

    audio_path: Path
    duration_sec: float


@dataclass(frozen=True)
class PublishMetadata:
    """Metadata for YouTube upload."""

    title: str
    description: str
    tags: tuple[str, ...] = ()
    privacy_status: str = "unlisted"
    category_id: str = "28"
    contains_synthetic_media: bool = False


@dataclass(frozen=True)
class PublishResult:
    """Result returned by a publisher port."""

    video_id: str
    channel_id: str
    url: str
    privacy_status: str
