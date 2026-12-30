"""Free public-domain video B-roll adapter (NASA Images/Video API & Wikimedia Commons)."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

from pipeline.adapters.visuals_charts import ChartVisualsAdapter
from pipeline.core.domain.models import VideoFormat

_NASA_SEARCH_URL = "https://images-api.nasa.gov/search"
_COMMONS_API_URL = "https://commons.wikimedia.org/w/api.php"
_USER_AGENT = "AntigravityYouTubePipeline/1.0 (https://github.com/badalsharmaa)"

_BLOCKED_BROLL_TERMS = (
    "interview",
    "briefing",
    "press",
    "conference",
    "top 20",
    "top 10",
    "countdown",
    "explained",
    "explainer",
    "animated",
    "cartoon",
    "mms",
    "webinar",
    "podcast",
    "panel",
    "speech",
    "remarks",
    "trailer",
    "promo",
    "town hall",
    "q&a",
)


def is_clean_broll_metadata(title: str, description: str = "") -> bool:
    """Reject talking-head interviews, countdowns, promos, and cartoon explainers."""
    haystack = f"{title} {description}".lower()
    return not any(term in haystack for term in _BLOCKED_BROLL_TERMS)


def _http_get_json(url: str, timeout: int = 15) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def search_nasa_video(query: str) -> str | None:
    """Return a clean direct MP4 URL from NASA's public-domain media API (no key needed)."""
    qs = urllib.parse.urlencode({"q": query, "media_type": "video", "page_size": 12})
    data = _http_get_json(f"{_NASA_SEARCH_URL}?{qs}")
    items = data.get("collection", {}).get("items", [])
    for item in items:
        meta = (item.get("data") or [{}])[0]
        if not is_clean_broll_metadata(
            meta.get("title", ""), meta.get("description", "")
        ):
            continue
        manifest_url = item.get("href")
        if not manifest_url:
            continue
        try:
            assets = _http_get_json(manifest_url)
            if isinstance(assets, list):
                mp4s = [u for u in assets if isinstance(u, str) and u.lower().endswith(".mp4")]
                # Prefer medium/mobile/preview mp4 over 4K multi-GB masters
                for u in mp4s:
                    if any(tag in u.lower() for tag in ("~medium", "~mobile", "~small", "~preview")):
                        return u
                if mp4s:
                    return mp4s[0]
        except Exception:
            continue
    return None


def search_wikimedia_video(query: str) -> str | None:
    """Return a direct public-domain WebM/MP4 URL from Wikimedia Commons."""
    qs = urllib.parse.urlencode({
        "action": "query",
        "generator": "search",
        "gsrsearch": f"{query} filetype:video",
        "gsrnamespace": "6",
        "gsrlimit": "5",
        "prop": "imageinfo",
        "iiprop": "url|mime",
        "format": "json",
    })
    data = _http_get_json(f"{_COMMONS_API_URL}?{qs}")
    pages = data.get("query", {}).get("pages", {})
    for page in pages.values():
        for info in page.get("imageinfo", []):
            mime = info.get("mime", "")
            url = info.get("url")
            if url and ("mp4" in mime or "webm" in mime):
                return url
    return None


class FreeHybridVideoAdapter:
    """Fetches free public-domain motion B-roll (NASA / Wikimedia) with PNG fallback."""

    def __init__(
        self,
        source_priority: tuple[str, ...] = ("nasa", "wikimedia"),
        cache_dir: Path | None = None,
        theme: str = "cosmic",
        clip_duration_sec: float = 6.0,
        use_procedural_fallback: bool = True,
    ) -> None:
        self._sources = source_priority
        self._cache_dir = cache_dir or (
            Path(__file__).resolve().parent.parent / "assets" / "video_cache"
        )
        self._theme = theme
        self._fallback = ChartVisualsAdapter(theme=theme)
        self._clip_duration = clip_duration_sec
        self._use_procedural = use_procedural_fallback

    def _download_and_normalize(
        self, url: str, aspect: VideoFormat, out_path: Path
    ) -> Path:
        self._cache_dir.mkdir(parents=True, exist_ok=True)
        out_path.parent.mkdir(parents=True, exist_ok=True)

        key = hashlib.sha256(f"{url}:{aspect.value}".encode()).hexdigest()[:16]
        cached_mp4 = self._cache_dir / f"{key}.mp4"

        if not cached_mp4.exists():
            raw_ext = ".webm" if ".webm" in url.lower() else ".mp4"
            raw_file = self._cache_dir / f"{key}_raw{raw_ext}"
            req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw_file.write_bytes(resp.read())

            ffmpeg = shutil.which("ffmpeg")
            if not ffmpeg:
                raise RuntimeError("ffmpeg is required to normalize video clips.")
            w, h = aspect.resolution
            vf = (
                f"scale={w}:{h}:force_original_aspect_ratio=increase,"
                f"crop={w}:{h},fps=30,format=yuv420p"
            )
            subprocess.run(
                [
                    ffmpeg,
                    "-y",
                    "-ss",
                    "5",
                    "-i",
                    str(raw_file),
                    "-t",
                    str(self._clip_duration),
                    "-an",
                    "-vf",
                    vf,
                    "-c:v",
                    "libx264",
                    "-colorspace",
                    "bt709",
                    "-color_primaries",
                    "bt709",
                    "-color_trc",
                    "bt709",
                    "-preset",
                    "fast",
                    "-crf",
                    "23",
                    str(cached_mp4),
                ],
                check=True,
                capture_output=True,
            )
            raw_file.unlink(missing_ok=True)

        mp4_out = out_path.with_suffix(".mp4")
        shutil.copy2(cached_mp4, mp4_out)
        return mp4_out

    def generate_scene(
        self, prompt: str, aspect: VideoFormat, out_path: Path
    ) -> Path:
        if prompt.strip().lower().startswith("procedural:"):
            preset = prompt.split(":", 1)[1].strip().lower()
            return Path(f"procedural_{self._theme}_{preset}")

        for src in self._sources:
            try:
                url = (
                    search_nasa_video(prompt)
                    if src == "nasa"
                    else search_wikimedia_video(prompt)
                )
                if url:
                    return self._download_and_normalize(url, aspect, out_path)
            except Exception:
                continue
        if self._use_procedural:
            return Path(f"procedural_{self._theme}")
        return self._fallback.generate_scene(prompt, aspect, out_path)
