"""Headless Remotion video renderer adapter."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from pipeline.core.domain.models import RenderManifest


class RemotionRendererAdapter:
    """Renders a RenderManifest to MP4 via Remotion CLI."""

    def __init__(self, remotion_dir: Path | None = None) -> None:
        self._remotion_dir = remotion_dir or (
            Path(__file__).resolve().parent / "remotion"
        )

    @staticmethod
    def _stage_file(src: Path | None, staging_dir: Path) -> str | None:
        if src is None:
            return None
        if str(src).startswith("procedural_"):
            return str(src)
        dest = staging_dir / src.name
        if src.resolve() != dest.resolve():
            shutil.copy2(src, dest)
        return f"staging/{src.name}"

    @staticmethod
    def serialize_manifest(
        manifest: RenderManifest, staging_dir: Path | None = None
    ) -> dict:
        """Convert RenderManifest into JSON props consumed by Remotion."""
        def _resolve_path(p: Path | None) -> str | None:
            if p is None:
                return None
            if staging_dir is not None:
                return RemotionRendererAdapter._stage_file(p, staging_dir)
            return str(p)

        return {
            "channelSlug": manifest.channel_slug,
            "templateId": manifest.template_id,
            "format": manifest.format.value,
            "width": manifest.width,
            "height": manifest.height,
            "fps": manifest.effective_fps,
            "totalDurationSec": manifest.total_duration_sec,
            "scenes": [
                {
                    "sceneId": s.scene_id,
                    "narrationText": s.narration_text,
                    "startSec": s.start_sec,
                    "endSec": s.end_sec,
                    "motionType": s.motion_type,
                    "callout": s.callout,
                    "isPatternInterrupt": s.is_pattern_interrupt,
                    "assetPath": _resolve_path(s.asset_path),
                    "audioPath": _resolve_path(s.audio_path),
                }
                for s in manifest.scenes
            ],
            "wordTimestamps": [
                {
                    "word": w.word,
                    "startSec": w.start_sec,
                    "endSec": w.end_sec,
                }
                for w in manifest.word_timestamps
            ],
        }

    def render(self, manifest: RenderManifest, template_id: str) -> Path:
        if manifest.output_path is None:
            raise ValueError("RenderManifest.output_path must be set.")
        out_abs = manifest.output_path.resolve()
        out_abs.parent.mkdir(parents=True, exist_ok=True)

        staging_dir = self._remotion_dir / "public" / "staging"
        if staging_dir.exists():
            shutil.rmtree(staging_dir)
        staging_dir.mkdir(parents=True, exist_ok=True)

        props_file = out_abs.with_suffix(".props.json")
        props_file.write_text(
            json.dumps(self.serialize_manifest(manifest, staging_dir), indent=2),
            encoding="utf-8",
        )

        npx = shutil.which("npx")
        if not npx:
            raise RuntimeError("npx is required to run Remotion.")

        comp_id = f"{template_id}-{'9x16' if manifest.height > manifest.width else '16x9'}"
        cmd = [
            npx,
            "remotion",
            "render",
            "src/index.ts",
            comp_id,
            str(out_abs),
            f"--props={props_file}",
            "--image-format=jpeg",
        ]
        for browser in ("/usr/bin/chromium", "/usr/bin/google-chrome"):
            if Path(browser).exists():
                cmd.append(f"--browser-executable={browser}")
                break
        subprocess.run(cmd, cwd=self._remotion_dir, check=True)
        return out_abs
