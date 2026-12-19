# Skill 00: Multi-Channel YouTube Pipeline Orchestrator

## Purpose
Coordinate the end-to-end YouTube automation workflow across multiple isolated channels—from trend discovery to final upload and 48-hour analytics review—while keeping every channel's niche, assets, and OAuth credentials strictly separated.

## Prerequisites
- Channel registered in `config/channels.yaml`
- Channel workspace cloned from `channels/_template/` to `channels/<channel_slug>/`
- Google OAuth connected (required ONLY for Stage 5 upload/analytics; Stages 1–4 work offline/with web research)

## Pipeline Stages
1. **Trend Research (`skills/01-trend-research.md`)**
   - Output: `channels/<slug>/01_research/YYYY-MM-DD_<topic_slug>.md`
2. **Content Planning & Packaging (`skills/02-content-planner.md`)**
   - Output: `channels/<slug>/02_plans/YYYY-MM-DD_<topic_slug>_plan.md`
3. **Script Writing (`skills/03-script-writer.md`)**
   - Output: `channels/<slug>/03_scripts/YYYY-MM-DD_<topic_slug>_script.md` (Long-form + Shorts cuts)
4. **Video Production (`skills/04-video-production.md`)**
   - Output: `channels/<slug>/04_production/<topic_slug>/final_16x9.mp4`, `short_1.mp4`, `thumbnail.png`
5. **Publish & 48h Analytics (`skills/05-publish-and-analytics.md`)**
   - Output: `channels/<slug>/05_published/YYYY-MM-DD_<video_id>.json`

## Channel Routing Rules
- **Never** mix assets, scripts, or OAuth tokens between channels.
- Always verify `<channel_slug>` against `config/channels.yaml` before writing files or calling `youtube-studio-mcp`.
- Default upload state is `unlisted` until human/Sensei QA approval.
