# YouTube Multi-Channel Automation Workspace

This workspace houses the **YouTube MCP Server** and modular **automation skills** for running multiple YouTube channels cleanly and without cross-contamination.

## Directory Structure
- `mcp/youtube-mcp-server/` — Cloned `pauling-ai/youtube-mcp-server` (YouTube Data API v3, Analytics API, Reporting API; ~40 tools) with local Python `.venv`.
- `mcp/mcp_config.template.json` — Template MCP configuration showing how to wire per-channel OAuth tokens.
- `config/channels.yaml` — Master registry mapping each channel slug to its niche, workspace, upload defaults, and OAuth token path.
- `config/credentials/` — Store your Google Cloud `client_secret.json` and per-channel `token_<slug>.json` files here.
- `skills/` — Modular workflow playbooks (`00-orchestrator.md` through `05-publish-and-analytics.md`).
- `channels/_template/` — Blueprint folder; copy to `channels/<channel_slug>/` for every new channel.

## Quick Start: Connecting Google OAuth (Later)
1. In **Google Cloud Console**, create a project and enable:
   - **YouTube Data API v3**
   - **YouTube Analytics API**
   - **YouTube Reporting API**
2. Configure **OAuth consent screen** (External) and add the Google account(s) that **own** your YouTube channels as Test Users.
3. Create **OAuth Client ID** (Application type: **Desktop app**) and save the downloaded JSON to:
   `config/credentials/client_secret.json`
4. Run `/ask_badal` (or ask Badal Sensei) to wire `youtube-studio-mcp` into your partition's MCP config using `mcp/mcp_config.template.json`.
5. For **multiple channels**, keep a separate `token_<channel_slug>.json` per channel and always run `youtube_get_channel(mine=True)` before uploading.
