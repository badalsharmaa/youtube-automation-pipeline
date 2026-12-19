# Skill 04: Video Production & Assembly

## Goal
Transform the approved script into a finished, captioned `.mp4` (plus Shorts cuts and thumbnail) inside the channel's isolated production folder.

## Inputs
- Script from `channels/<slug>/03_scripts/`
- Output dir: `channels/<slug>/04_production/<topic_slug>/`

## Workflow
1. **Voiceover Generation:**
   - Generate clean narration audio (`voiceover.wav` / `.mp3`) matching the channel's persona.
2. **Visuals & B-Roll Gathering:**
   - Collect/generate scene-matched clips, screenshots, or AI-generated visuals per `[VISUAL]` cues.
   - Enforce dynamic pacing: visual change or motion every 2–4 seconds.
3. **Assembly & Subtitles (`ffmpeg` / Python):**
   - Stitch visuals + voiceover + subtle background music (-22 LUFS under VO).
   - Burn in crisp, bold word-timed captions (especially for Shorts `1080x1920`).
   - Export `final_16x9.mp4` (H.264, AAC, 1080p/4K) and `short_1.mp4` (`1080x1920`).
4. **Thumbnail Creation:**
   - Generate/export `thumbnail.png` (`1280x720`, <2MB) matching the Packaging Plan.
5. **QA Checklist:**
   - Audio levels balanced? No dead air >1.5s? Captions readable on mobile?
