# Skill 04b: Production Quality & Neuro-Attention QA Gate

## Goal
Verify every rendered video (`final_16x9.mp4` and `short_1.mp4`) against **psychoacoustic, cognitive-attention, and technical broadcast standards** *before* it is allowed to enter Stage 5 (Upload).

## 1. Psychoacoustic & Loudness Checks (`ffmpeg` `ebur128` / `loudnorm`)
- **Integrated Loudness:** Target **-14 LUFS** (±1.0 LU) — YouTube's native stereo normalization standard.
- **True Peak:** Maximum **-1.0 dBTP** (prevents digital clipping and ear fatigue).
- **Audio Bed Separation:** Background music must sit **-25 to -30 LUFS** (roughly 11–16 LU below voiceover) using low-beat/slow-modulation instrumentals so it never competes with speech intelligibility.
- **No Unintentional Dead Air:** Automated check for silences > 0.8s outside intentional dramatic pauses.

## 2. Human Mind & Habituation Guardrails
The human brain habituates to predictable stimuli within **7–10 seconds**. Every video must pass:
- **First 15s Hook Density:** Visual cut/motion every **3–5 seconds**, zero generic intros, immediate stakes, and audio punctuation (riser/whoosh/sub-hit) on the hook transition.
- **Cadence & Micro-Pacing:** Narration must vary tempo (fast context → deliberate slowdown before reveals + 0.3–0.5s intentional silence before key pivots) rather than flat robotic monotone.
- **Pattern Interrupts:** Every **15–30 seconds** in the body, pair a visual shift (scale zoom, chart, B-roll cut) with a subtle auditory cue (Foley, music swell, or beat drop) — audiovisual synchrony spikes cognitive saliency.
- **Open Loops:** At least one unresolved curiosity loop every **90 seconds**.

## 3. Visual & Caption Verification
- **Resolution & Frame Rate:** `1920x1080` (16:9) or `1080x1920` (9:16), constant 24/30/60 fps, H.264 + AAC.
- **Mobile Legibility:** Subtitles/captions centered in safe zones (not covered by YouTube Shorts UI on bottom/right), high contrast, no typos.

## QA Verdict
- **PASS:** Proceed to `skills/05-publish-and-analytics.md` (upload as `unlisted`).
- **FAIL:** Log exact timestamped defects and route back to `skills/03-script-writer.md` or `skills/04-video-production.md`.
