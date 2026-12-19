"""Single CLI entrypoint for the multi-channel YouTube automation pipeline."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from pipeline.adapters.audio_ffmpeg import FFmpegMasterAdapter
from pipeline.adapters.captions_whisper import FasterWhisperCaptionAdapter
from pipeline.adapters.qa_ffmpeg import FFmpegQAInspector
from pipeline.adapters.qa_visual import FFmpegVisualQAInspector
from pipeline.adapters.renderer_remotion import RemotionRendererAdapter
from pipeline.adapters.tts_kokoro import KokoroTTSAdapter
from pipeline.adapters.tts_local import LocalPiperTTSAdapter
from pipeline.adapters.visuals_charts import ChartVisualsAdapter
from pipeline.adapters.visuals_free_video import FreeHybridVideoAdapter
from pipeline.core.domain.models import (
    ChannelProfile,
    Scene,
    Script,
    VideoFormat,
)
from pipeline.core.domain.rules import validate_audio_metrics
from pipeline.core.use_cases.produce_video import produce_video

_YOUTUBE_ROOT = Path(__file__).resolve().parent.parent


def load_channel_profile(
    channel_slug: str,
    config_path: Path | None = None,
) -> ChannelProfile:
    """Load and validate a ChannelProfile from config/channels.yaml."""
    cfg_file = config_path or (_YOUTUBE_ROOT / "config" / "channels.yaml")
    data = yaml.safe_load(cfg_file.read_text(encoding="utf-8"))
    channels = data.get("channels", {})
    if channel_slug not in channels:
        raise KeyError(f"Unknown channel_slug '{channel_slug}' in {cfg_file}")

    raw = channels[channel_slug]
    formats = tuple(
        VideoFormat.SHORTS_9_16 if "9_16" in f or "9:16" in f else VideoFormat.LONG_FORM_16_9
        for f in raw.get("formats", ["long_form_16_9"])
    )
    upload = raw.get("upload_defaults", {})
    auth = raw.get("auth", {})

    return ChannelProfile(
        slug=channel_slug,
        display_name=raw["display_name"],
        channel_id=raw["channel_id"],
        workspace=_YOUTUBE_ROOT / raw["workspace"],
        niche=raw["niche"],
        tone=raw["tone"],
        formats=formats,
        category_id=str(upload.get("category_id", "28")),
        privacy_status=upload.get("privacy_status", "unlisted"),
        default_language=upload.get("default_language", "en"),
        token_file=(_YOUTUBE_ROOT / auth["token_file"]) if "token_file" in auth else None,
    )


def load_script_json(script_path: Path) -> Script:
    """Load a Script dataclass from a JSON file."""
    raw = json.loads(script_path.read_text(encoding="utf-8"))
    fmt = VideoFormat(raw.get("format", "9:16"))
    scenes = tuple(
        Scene(
            scene_id=s["scene_id"],
            narration_text=s["narration_text"],
            visual_prompt=s["visual_prompt"],
            start_sec=float(s["start_sec"]),
            end_sec=float(s["end_sec"]),
            motion_type=s.get("motion_type", "ken_burns"),
            sfx_cue=s.get("sfx_cue"),
            callout=s.get("callout"),
            is_pattern_interrupt=bool(s.get("is_pattern_interrupt", False)),
            asset_path=Path(s["asset_path"]) if s.get("asset_path") else None,
            audio_path=Path(s["audio_path"]) if s.get("audio_path") else None,
        )
        for s in raw["scenes"]
    )
    return Script(
        channel_slug=raw["channel_slug"],
        title=raw["title"],
        format=fmt,
        scenes=scenes,
        open_loop_timestamps=tuple(float(t) for t in raw.get("open_loop_timestamps", [])),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pipeline.cli")
    sub = parser.add_subparsers(dest="command", required=True)

    p_prod = sub.add_parser("produce", help="Produce & Neuro-QA a video from a script JSON")
    p_prod.add_argument("--channel", required=True, help="Channel slug from channels.yaml")
    p_prod.add_argument("--script", required=True, type=Path, help="Path to script JSON")
    p_prod.add_argument("--template", default="CosmicWhatIf", help="Remotion template ID")
    p_prod.add_argument("--work-dir", type=Path, default=None, help="Output build directory")
    p_prod.add_argument("--music", type=Path, default=None, help="Optional background music path")
    p_prod.add_argument(
        "--visuals",
        choices=("hybrid", "charts"),
        default="hybrid",
        help="Visual provider: hybrid (free NASA/Wikimedia video + fallback) or charts",
    )
    p_prod.add_argument(
        "--tts",
        choices=("kokoro", "piper"),
        default="kokoro",
        help="TTS engine: kokoro (Kokoro-82M human-grade) or piper",
    )
    p_prod.add_argument(
        "--proxy",
        action="store_true",
        help="Fast 50%% resolution @ 15fps animatic proxy render for pacing/caption review",
    )

    p_qa = sub.add_parser("qa", help="Run FFmpeg psychoacoustic QA on an existing video")
    p_qa.add_argument("--video", required=True, type=Path, help="Path to MP4 video")

    args = parser.parse_args(argv)

    if args.command == "qa":
        inspector = FFmpegQAInspector()
        metrics = inspector.inspect_audio(args.video)
        violations = validate_audio_metrics(metrics)
        print(json.dumps({
            "passed": len(violations) == 0,
            "integrated_lufs": metrics.integrated_lufs,
            "true_peak_dbtp": metrics.true_peak_dbtp,
            "silence_gaps_sec": metrics.silence_gaps_sec,
            "violations": violations,
        }, indent=2))
        return 0 if not violations else 1

    channel = load_channel_profile(args.channel)
    script = load_script_json(args.script)
    work_dir = args.work_dir or (channel.workspace / "builds" / args.script.stem)
    theme = "untold" if "wealth" in channel.slug else "cosmic"

    voice_cfg = {"length_scale": 0.88 if script.format is VideoFormat.SHORTS_9_16 else 0.95}
    visuals_adapter = (
        FreeHybridVideoAdapter(theme=theme)
        if args.visuals == "hybrid"
        else ChartVisualsAdapter(theme=theme)
    )

    tts_adapter = KokoroTTSAdapter() if args.tts == "kokoro" else LocalPiperTTSAdapter()

    final_path, report = produce_video(
        channel=channel,
        script=script,
        template_id=args.template,
        work_dir=work_dir,
        tts=tts_adapter,
        captions=FasterWhisperCaptionAdapter(),
        visuals=visuals_adapter,
        renderer=RemotionRendererAdapter(),
        master=FFmpegMasterAdapter(),
        qa_inspector=FFmpegQAInspector(),
        voice_cfg=voice_cfg,
        music_path=args.music,
        visual_qa=FFmpegVisualQAInspector(),
        proxy=args.proxy,
    )
    print(json.dumps({
        "output": str(final_path),
        "passed": report.passed,
        "violations": list(report.violations),
        "integrated_lufs": report.metrics.integrated_lufs,
        "true_peak_dbtp": report.metrics.true_peak_dbtp,
    }, indent=2))
    return 0 if report.passed else 1


if __name__ == "__main__":
    sys.exit(main())
