# Skill 02: Content Planner & Packaging-First Design

## Goal
Select the winning topic for the target channel, design the **Title + Thumbnail** packaging *before* scripting, and lock the publishing slot.

## Inputs
- Research brief from `channels/<slug>/01_research/`
- `channels/<slug>/channel_profile.yaml`

## Workflow
1. **Packaging First (Title + Thumbnail Synergy):**
   - Draft **3 Title variants** (curiosity-driven, <60 chars, no clickbait lies).
   - Design **Thumbnail Concept** (max 3–4 words on image, high contrast, visual focal point).
   - Rule: *The thumbnail poses a question; the title answers it (or vice versa)—never repeat the exact same text.*
2. **Format Decision:**
   - Long-form (8–12 min, 16:9) + 2–3 derivative Shorts (30–55 sec, 9:16), OR standalone Short.
3. **Schedule Slot:**
   - Assign target publish date/time using `optimal_publish_days` and `optimal_publish_time_ist` from `channel_profile.yaml`.
4. **Save Plan:**
   - Write to `channels/<slug>/02_plans/YYYY-MM-DD_<topic_slug>_plan.md` with status `READY_FOR_SCRIPT`.
