"""Unit tests for Phase 2 open-source adapters."""

from pathlib import Path

from pipeline.adapters.audio_ffmpeg import resolve_sfx_path
from pipeline.adapters.captions_whisper import merge_punctuation_tokens
from pipeline.adapters.renderer_remotion import RemotionRendererAdapter
from pipeline.adapters.visuals_charts import ChartVisualsAdapter
from pipeline.adapters.visuals_free_video import FreeHybridVideoAdapter
from pipeline.core.domain.models import (
    RenderManifest,
    Scene,
    VideoFormat,
    WordTimestamp,
)


def test_chart_visuals_generates_scene_and_chart(tmp_path: Path) -> None:
    adapter = ChartVisualsAdapter(theme="untold")
    scene_png = adapter.generate_scene(
        "The 1920s leaded gasoline monopoly",
        VideoFormat.SHORTS_9_16,
        tmp_path / "scene.png",
    )
    assert scene_png.exists()
    assert scene_png.stat().st_size > 1000

    chart_png = adapter.generate_line_chart(
        "Atmospheric Lead Levels",
        ["1920", "1950", "1975", "1990"],
        [10.0, 45.0, 88.0, 12.0],
        VideoFormat.SHORTS_9_16,
        tmp_path / "chart.png",
    )
    assert chart_png.exists()
    assert chart_png.stat().st_size > 1000


def test_remotion_manifest_serialization() -> None:
    manifest = RenderManifest(
        channel_slug="science_what_if",
        template_id="CosmicWhatIf",
        format=VideoFormat.SHORTS_9_16,
        scenes=(
            Scene("s1", "Hook", "Earth", 0.0, 3.5, callout="10% SHIELD", is_pattern_interrupt=True),
        ),
        word_timestamps=(WordTimestamp("Hook", 0.1, 0.5),),
    )
    props = RemotionRendererAdapter.serialize_manifest(manifest)
    assert props["width"] == 1080
    assert props["height"] == 1920
    assert props["scenes"][0]["sceneId"] == "s1"
    assert props["scenes"][0]["callout"] == "10% SHIELD"
    assert props["wordTimestamps"][0]["word"] == "Hook"


def test_merge_punctuation_tokens_fixes_split_numbers() -> None:
    raw = [
        WordTimestamp("780", 1.0, 1.3),
        WordTimestamp(",000", 1.3, 1.6),
        WordTimestamp("years", 1.6, 1.9),
    ]
    merged = merge_punctuation_tokens(raw)
    assert [w.word for w in merged] == ["780,000", "years"]
    assert merged[0].start_sec == 1.0
    assert merged[0].end_sec == 1.6


def test_resolve_sfx_library_cues() -> None:
    for cue in ("sub_drop", "whoosh", "ui_pop"):
        path = resolve_sfx_path(cue)
        assert path is not None and path.exists()


def test_free_hybrid_video_falls_back_cleanly(tmp_path: Path) -> None:
    proc_adapter = FreeHybridVideoAdapter(source_priority=(), cache_dir=tmp_path / "cache")
    proc_out = proc_adapter.generate_scene("Fallback test", VideoFormat.SHORTS_9_16, tmp_path / "out.png")
    assert str(proc_out) == "procedural_cosmic"

    png_adapter = FreeHybridVideoAdapter(
        source_priority=(), cache_dir=tmp_path / "cache", use_procedural_fallback=False
    )
    out = png_adapter.generate_scene("Fallback test", VideoFormat.SHORTS_9_16, tmp_path / "out.png")
    assert out.exists() and out.suffix == ".png"


def test_nasa_broll_filter_and_procedural_prefix(tmp_path: Path) -> None:
    from pipeline.adapters.visuals_free_video import is_clean_broll_metadata

    assert not is_clean_broll_metadata("Top 20 Earth Images of 2020", "")
    assert not is_clean_broll_metadata("NASA Scientist Interview on Oceans", "")
    assert not is_clean_broll_metadata("MMS Explained Cartoon", "animated overview")
    assert is_clean_broll_metadata("ISS Earth Horizon Orbit 4K", "Spacecraft view of Earth")

    proc_adapter = FreeHybridVideoAdapter(source_priority=(), cache_dir=tmp_path / "cache")
    preset_path = proc_adapter.generate_scene(
        "procedural:solar_orbits", VideoFormat.SHORTS_9_16, tmp_path / "out.png"
    )
    assert str(preset_path) == "procedural_cosmic_solar_orbits"


def test_merge_punctuation_tokens_merges_hyphens() -> None:
    from pipeline.core.domain.models import WordTimestamp

    words = [
        WordTimestamp("super", 0.0, 0.3),
        WordTimestamp("-ocean.", 0.3, 0.6),
        WordTimestamp("mega-", 0.7, 0.9),
        WordTimestamp("tsunami", 0.9, 1.2),
    ]
    merged = merge_punctuation_tokens(words)
    assert [w.word for w in merged] == ["super-ocean.", "mega-tsunami"]
