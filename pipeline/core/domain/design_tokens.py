"""Single source of truth for channel visual, safe-zone, and motion design tokens."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ThemeTokens:
    name: str
    bg_hex: str
    accent_hex: str
    text_hex: str
    muted_hex: str
    bg_rgb: tuple[int, int, int]
    accent_rgb: tuple[int, int, int]
    text_rgb: tuple[int, int, int]


COSMIC_THEME = ThemeTokens(
    name="cosmic",
    bg_hex="#060913",
    accent_hex="#38BDF8",
    text_hex="#F8FAFC",
    muted_hex="#94A3B8",
    bg_rgb=(6, 9, 19),
    accent_rgb=(56, 189, 248),
    text_rgb=(248, 250, 252),
)

UNTOLD_THEME = ThemeTokens(
    name="untold",
    bg_hex="#101218",
    accent_hex="#D4AF37",
    text_hex="#F0ECE0",
    muted_hex="#94A3B8",
    bg_rgb=(16, 18, 24),
    accent_rgb=(212, 175, 55),
    text_rgb=(240, 236, 224),
)

THEMES: dict[str, ThemeTokens] = {
    "cosmic": COSMIC_THEME,
    "untold": UNTOLD_THEME,
}


@dataclass(frozen=True)
class SafeZoneTokens:
    """YouTube Shorts & Long-Form safe-zone margins."""

    shorts_top_margin_px: int = 380
    shorts_bottom_margin_px: int = 380
    shorts_right_margin_px: int = 120
    chart_top_adjust: float = 0.84
    chart_bottom_adjust: float = 0.16
    min_pan_scale: float = 1.08
    max_zoom_scale: float = 1.14


SAFE_ZONES = SafeZoneTokens()


def get_theme(name: str) -> ThemeTokens:
    return THEMES.get(name, COSMIC_THEME)
