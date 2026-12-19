# Skill 05: Multi-Channel Publish & 48h Analytics Audit

## Goal
Upload the finished video to the **exact** target YouTube channel using its isolated OAuth token, apply SEO metadata + thumbnail, and review performance 48 hours later.

## Inputs
- `channels/<slug>/04_production/<topic_slug>/final_16x9.mp4` + `thumbnail.png`
- `channels/<slug>/02_plans/` (title, description, tags, schedule)
- Channel OAuth token from `config/channels.yaml`

## Tools Used (`youtube-studio-mcp`)
- `youtube_auth_status` (verify active channel & remaining daily quota!)
- `youtube_get_channel` (`mine=True` — **MANDATORY sanity check** to confirm you are authenticated to the intended channel before uploading)
- `youtube_upload_video` (always upload as `unlisted` or `private` with `publishAt` schedule)
- `youtube_set_thumbnail`
- `youtube_add_to_playlist` (optional, per `channel_profile.yaml`)
- `youtube_analytics_video_detail` & `youtube_analytics_overview` (48h post-publish)

## Workflow
1. **Pre-Flight Channel Verification:**
   - Run `youtube_get_channel(mine=True)` and verify `channel_id` matches `config/channels.yaml` for `<slug>`. **Abort immediately if mismatched.**
2. **Upload & Package:**
   - Call `youtube_upload_video` with title, SEO description (including timestamps/chapters), tags, `category_id`, and `privacy_status: "unlisted"` (or scheduled).
   - Call `youtube_set_thumbnail` with `thumbnail.png`.
   - Log result (`video_id`, URL, timestamp) to `channels/<slug>/05_published/YYYY-MM-DD_<video_id>.json`.
3. **48-Hour Feedback Loop:**
   - Query `youtube_analytics_video_detail` for CTR, Average View Duration (AVD), and retention drop-offs.
   - Feed insights back into `skills/01-trend-research.md` and `skills/02-content-planner.md` for the next cycle.
