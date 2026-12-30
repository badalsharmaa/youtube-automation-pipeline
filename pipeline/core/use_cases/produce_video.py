"""Use case: End-to-end video production orchestration."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from pipeline.core.domain.models import (
    ChannelProfile,
    QualityReport,
    RenderManifest,
    Scene,
    Script,
    WordTimestamp,
)
from pipeline.core.domain.rules import (
    validate_channel_isolation,
    validate_visual_pacing,
)
from pipeline.core.ports.caption_port import CaptionPort
from pipeline.core.ports.master_port import MasterPort
from pipeline.core.ports.qa_port import QAInspectorPort
from pipeline.core.ports.renderer_port import RendererPort
from pipeline.core.ports.tts_port import TTSPort
from pipeline.core.ports.visual_port import VisualPort
from pipeline.core.use_cases.run_neuro_qa import run_neuro_qa


def produce_video(
    channel: ChannelProfile,
    script: Script,
    template_id: str,
    work_dir: Path,
    tts: TTSPort,
    captions: CaptionPort,
    visuals: VisualPort,
    renderer: RendererPort,
    master: MasterPort,
    qa_inspector: QAInspectorPort,
    voice_cfg: dict | None = None,
    music_path: Path | None = None,
    visual_qa: object | None = None,
    proxy: bool = False,
) -> tuple[Path, QualityReport]:
    """Orchestrate TTS -> Captions -> Visuals -> Render -> Master -> Neuro-QA."""
    isolation_errors = validate_channel_isolation(channel, script.channel_slug)
    if isolation_errors:
        raise ValueError("; ".join(isolation_errors))

    work_dir.mkdir(parents=True, exist_ok=True)
    voice_cfg = voice_cfg or {}

    prepared_scenes: list[Scene] = []
    all_words: list[WordTimestamp] = []
    cursor_sec = 0.0

    for scene in script.scenes:
        audio_path = scene.audio_path
        if audio_path is None:
            audio_res = tts.synthesize(
                scene.narration_text,
                voice_cfg,
                work_dir / f"{scene.scene_id}.wav",
            )
            audio_path = audio_res.audio_path
            actual_dur = max(scene.duration_sec, audio_res.duration_sec + 0.15)
        else:
            actual_dur = scene.duration_sec

        scene_start = cursor_sec
        scene_end = scene_start + actual_dur
        cursor_sec = scene_end

        try:
            aligned = captions.align(audio_path, prompt=scene.narration_text)  # type: ignore[call-arg]
        except TypeError:
            aligned = captions.align(audio_path)
        for wt in aligned:
            all_words.append(
                WordTimestamp(
                    word=wt.word,
                    start_sec=scene_start + wt.start_sec,
                    end_sec=scene_start + wt.end_sec,
                )
            )

        asset_path = scene.asset_path
        if asset_path is None:
            asset_path = visuals.generate_scene(
                scene.visual_prompt,
                script.format,
                work_dir / f"{scene.scene_id}.png",
            )

        if visual_qa is not None and hasattr(visual_qa, "verify_and_fix_scene_asset"):
            try:
                asset_path = visual_qa.verify_and_fix_scene_asset(asset_path, actual_dur)  # type: ignore[attr-defined]
            except ValueError:
                theme = "untold" if "untold" in template_id.lower() else "cosmic"
                asset_path = Path(f"procedural_{theme}")

        prepared_scenes.append(
            replace(
                scene,
                start_sec=scene_start,
                end_sec=scene_end,
                audio_path=audio_path,
                asset_path=asset_path,
            )
        )

    raw_video_path = work_dir / "raw_render.mp4"
    mastered_video_path = work_dir / "final_mastered.mp4"

    manifest = RenderManifest(
        channel_slug=channel.slug,
        template_id=template_id,
        format=script.format,
        scenes=tuple(prepared_scenes),
        word_timestamps=tuple(all_words),
        open_loop_timestamps=script.open_loop_timestamps,
        proxy=proxy,
        music_path=music_path,
        output_path=raw_video_path,
    )

    # Gate A (Pre-Render Preflight): fail fast on pacing/static-cap violations before rendering
    pre_violations = validate_visual_pacing(
        manifest.scenes,
        manifest.total_duration_sec,
        manifest.open_loop_timestamps,
    )
    if pre_violations:
        raise ValueError("Pre-render pacing gate failed: " + "; ".join(pre_violations))

    rendered_path = renderer.render(manifest, template_id)
    sfx_cues = tuple(
        (s.start_sec, s.sfx_cue) for s in prepared_scenes if s.sfx_cue is not None
    )
    final_path = master.master_audio(
        rendered_path, music_path, sfx_cues, mastered_video_path
    )
    report = run_neuro_qa(manifest, final_path, qa_inspector)

    # Gate B (Post-Render Visual/Spec QA): verify rendered H.264, resolution, and zero black segments
    if visual_qa is not None and hasattr(visual_qa, "inspect_rendered_video"):
        vis_violations = visual_qa.inspect_rendered_video(  # type: ignore[attr-defined]
            final_path, manifest.width, manifest.height
        )
        if vis_violations:
            all_v = report.violations + tuple(vis_violations)
            report = QualityReport(
                passed=False,
                violations=all_v,
                metrics=report.metrics,
            )

    return final_path, report
