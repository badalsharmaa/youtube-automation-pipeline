"""Matplotlib/Pillow visual & data-chart generator adapter."""

from __future__ import annotations

import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from pipeline.core.domain.design_tokens import SAFE_ZONES, get_theme
from pipeline.core.domain.models import VideoFormat


class ChartVisualsAdapter:
    """Generates moody documentary cards or data charts for scenes."""

    def __init__(self, theme: str = "cosmic") -> None:
        self._theme = theme
        self._tokens = get_theme(theme)

    def generate_scene(
        self, prompt: str, aspect: VideoFormat, out_path: Path
    ) -> Path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        width, height = aspect.resolution

        bg_color = self._tokens.bg_rgb
        accent = self._tokens.accent_rgb
        fg_color = self._tokens.text_rgb

        img = Image.new("RGB", (width, height), bg_color)
        draw = ImageDraw.Draw(img)

        # Subtle geometric border & accent bar
        margin = int(min(width, height) * 0.06)
        draw.rectangle(
            [margin, margin, width - margin, height - margin],
            outline=accent,
            width=3,
        )
        draw.rectangle(
            [margin * 2, int(height * 0.42), width - margin * 2, int(height * 0.42) + 4],
            fill=accent,
        )

        font = ImageFont.load_default()
        wrapped = textwrap.fill(prompt, width=36 if width < height else 64)
        draw.multiline_text(
            (width // 2, int(height * 0.48)),
            wrapped,
            fill=fg_color,
            font=font,
            anchor="ma",
            align="center",
        )
        img.save(out_path, format="PNG")
        return out_path

    def generate_line_chart(
        self,
        title: str,
        x_labels: list[str],
        values: list[float],
        aspect: VideoFormat,
        out_path: Path,
    ) -> Path:
        """Render a high-contrast dark-mode line chart via Matplotlib."""
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        out_path.parent.mkdir(parents=True, exist_ok=True)
        w_px, h_px = aspect.resolution
        dpi = 100
        fig, ax = plt.subplots(figsize=(w_px / dpi, h_px / dpi), dpi=dpi)
        fig.patch.set_facecolor(self._tokens.bg_hex)
        ax.set_facecolor(self._tokens.bg_hex)

        line_color = self._tokens.accent_hex
        ax.plot(x_labels, values, color=line_color, linewidth=4, marker="o", markersize=8)
        ax.set_title(title, color=self._tokens.text_hex, fontsize=24, pad=24, fontweight="bold")
        ax.tick_params(colors="#CBD5E1", labelsize=14)
        for spine in ax.spines.values():
            spine.set_color("#334155")
        ax.grid(color="#1E293B", linestyle="--", linewidth=1, alpha=0.7)

        fig.subplots_adjust(
            top=SAFE_ZONES.chart_top_adjust,
            bottom=SAFE_ZONES.chart_bottom_adjust,
            left=0.14,
            right=0.92,
        )
        fig.savefig(out_path, dpi=dpi, facecolor=fig.get_facecolor())
        plt.close(fig)
        return out_path
