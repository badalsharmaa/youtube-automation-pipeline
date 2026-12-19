# Skill 01: Trend & Outlier Research

## Goal
Identify high-potential, non-generic video topics tailored to a specific channel's niche before committing production resources.

## Inputs
- `channel_slug` (from `config/channels.yaml`)
- `channels/<slug>/channel_profile.yaml`

## Tools Used
- **With YouTube MCP:** `youtube_trending`, `youtube_search`, `youtube_search_suggestions`, `youtube_get_video`, `youtube_get_transcript`
- **Without YouTube MCP (Pre-Auth):** `search_web`, `research_news_search`, `research_fetch_webpage`

## Workflow
1. **Niche & Outlier Scan:**
   - Query `youtube_trending` (by region/category) and `youtube_search` for niche keywords.
   - Flag **outlier videos** (views significantly higher than the creator's subscriber count).
   - Cross-check Reddit, Google News, and X/tech feeds via `search_web` for rising narratives.
2. **Autocomplete & Intent Mining:**
   - Run `youtube_search_suggestions` on 3–5 seed keywords to capture real viewer phrasing.
3. **Topic Validation Gate (Must pass all 3):**
   - **Demand / CTR:** Clear curiosity gap or active search demand?
   - **Unique Angle:** Can we bring original synthesis, data, or storytelling (avoiding YouTube's "Inauthentic / Reused Content" policy)?
   - **Channel Fit:** Matches `channel_profile.yaml` niche and audience?
4. **Save Research Brief:**
   - Write to `channels/<slug>/01_research/YYYY-MM-DD_<topic_slug>.md` with:
     - Top 3–5 validated topic candidates
     - Reference outlier URLs + why they worked
     - Target keywords & unique angle
