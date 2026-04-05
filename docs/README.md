# YouTube Integration Plugin Documentation

## Overview

Upload, manage, search, and analyze YouTube content via the YouTube Data API v3. This plugin provides full channel management capabilities through Agent Zero.

## Contents

- [Quick Start](QUICKSTART.md) — Installation and first-use guide
- [Setup](SETUP.md) — Detailed configuration instructions
- [Development](DEVELOPMENT.md) — Contributing and development setup

## Architecture

The plugin uses Google's YouTube Data API v3 through the `google-api-python-client` library. Authentication is handled via Google OAuth 2.0, sharing the same credential pattern as the Google Suite plugin.

### Module Structure

- `helpers/youtube_auth.py` — OAuth2 credential management, token refresh, API key support
- `helpers/youtube_client.py` — Async YouTube API client wrapping sync google-api-python-client
- `helpers/sanitize.py` — Input validation (video IDs, channel IDs, URLs) and output formatting
- `tools/` — 8 tool implementations (upload, search, read, comment, playlist, manage, analytics, transcript)
- `api/` — Config API with OAuth flow and connection test endpoint
- `webui/` — Dashboard (main.html) and settings panel (config.html)

## Tools

| Tool | Description |
|------|-------------|
| `youtube_upload` | Upload videos with title, description, tags, privacy, category |
| `youtube_search` | Search videos, channels, playlists with ordering and region |
| `youtube_read` | Get video details, channel info, uploaded videos, subscriptions |
| `youtube_comment` | List, add, reply to, remove comments |
| `youtube_playlist` | List, create playlists; add/remove videos |
| `youtube_manage` | Update video metadata, remove videos, set thumbnails |
| `youtube_analytics` | Video stats (views, likes) and channel stats (subscribers) |
| `youtube_transcript` | Extract video captions/subtitles with timestamps |

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/plugins/youtube/youtube_test` | POST | Test connection and auth status |
| `/api/plugins/youtube/youtube_config_api` | GET/POST | Read/write config, OAuth flow |
