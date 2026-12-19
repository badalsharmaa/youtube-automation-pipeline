"""Automated CTR-focused thumbnail generator using design tokens."""

from __future__ import annotations

import shutil
import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from pipeline.core.domain.design_tokens import get_theme


def _load_bold_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def generate_thumbnail(
    source_asset: Path | None,
    hook_text: str,
    theme_name: str,
    out_path: Path,
    size: tuple[int, int] = (1280, 720),
) -> Path:
    """Generate a high-contrast 1280x720 thumbnail from a video/image asset."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tokens = get_theme(theme_name)
    width, height = size

    bg_img: Image.Image | None = None
    if source_asset is not None and not str(source_asset).startswith("procedural_") and source_asset.exists():
        if source_asset.suffix.lower() in {".mp4", ".webm", ".mov"}:
            ffmpeg = shutil.which("ffmpeg")
            if ffmpeg:
                frame_tmp = out_path.with_suffix(".frame.png")
                subprocess.run(
                    [ffmpeg, "-y", "-ss", "0.5", "-i", str(source_asset), "-frames:v", "1", str(frame_tmp)],
                    check=True,
                    capture_output=True,
                )
                bg_img = Image.open(frame_tmp).convert("RGB")
                frame_tmp.unlink(missing_ok=True)
        elif source_asset.suffix.lower() in {".png", ".jpg", ".jpeg"}:
            bg_img = Image.open(source_asset).convert("RGB")

    if bg_img is None:
        bg_img = Image.new("RGB", (width, height), tokens.bg_rgb)
    else:
        bg_img = bg_img.resize((width, height), Image.Resampling.LANCZOS)

    # Darken bottom/left gradient scrim for text contrast
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    ov_draw = ImageDraw.Draw(overlay)
    ov_draw.rectangle([0, 0, width, height], fill=(6, 9, 19, 110))
    ov_draw.rectangle([0, int(height * 0.55), width, height], fill=(6, 9, 19, 165))
    composited = Image.alpha_composite(bg_img.convert("RGBA"), overlay).convert("RGB")

    draw = ImageDraw.Draw(composited)
    # Accent frame bar
    draw.rectangle([0, 0, width, 12], fill=tokens.accent_rgb)
    draw.rectangle([0, height - 12, width, height], fill=tokens.accent_rgb)

    font = _load_bold_font(int(height * 0.11))
    wrapped = textwrap.fill(hook_text.upper(), width=18)
    draw.multiline_text(
        (width // 2 + 4, int(height * 0.50) + 4),
        wrapped,
        fill=(0, 0, 0),
        font=font,
        anchor="mm",
        align="center",
    )
    draw.multiline_text(
        (width // 2, int(height * 0.50)),
        wrapped,
        fill=tokens.accent_rgb,
        font=font,
        anchor="mm",
        align="center",
    )
    composited.save(out_path, format="JPEG", quality=92)
    return out_path
