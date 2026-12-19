# Skill 03: Retention-Engineered Script Writer

## Goal
Write a high-retention script tailored to the channel's voice, with visual/B-roll cues and pre-planned Shorts extraction points.

## Inputs
- Approved plan from `channels/<slug>/02_plans/`
- `channels/<slug>/channel_profile.yaml` (tone, banned cliches)

## Long-Form Retention Blueprint
- **0:00 – 0:30 | The Hook & Promise:** State the high-stakes problem, counter-intuitive truth, or visual proof immediately. Zero generic intros ("Hey guys, welcome back...").
- **0:30 – 2:00 | Context & Setup:** Why this matters right now; establish stakes quickly.
- **2:00 – 8:00 | Core Story (Open Loops):** 3–4 distinct chapters. Insert an **open loop** every ~90 seconds (*"We'll see why that failed in a moment, but first..."*) to reset viewer attention.
- **8:00 – End | Payoff & CTA:** Deliver the resolution to the opening promise, then pivot cleanly to a single next-video CTA (*"Watch this next..."*).

## Shorts Extraction Markers
- Mark 2–3 self-contained 30–50 second segments inside the script with `[SHORT_CLIP_START]` / `[SHORT_CLIP_END]` for automated repurposing.

## Output Format
Save to `channels/<slug>/03_scripts/YYYY-MM-DD_<topic_slug>_script.md` with two columns/blocks per scene:
- `[VO]`: Spoken narration (ready for TTS / voiceover)
- `[VISUAL]`: B-roll, motion graphic, screen recording, or AI clip prompt (2–4 sec pacing)
