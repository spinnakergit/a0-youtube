# YouTube Integration Plugin — Quick Start

## Prerequisites

- Agent Zero instance (Docker or local)
- Google Cloud project with YouTube Data API v3 enabled
- OAuth2 credentials (credentials.json) from Google Cloud Console

## Installation

```bash
# From inside the Agent Zero container:
cd /tmp
# Copy plugin files, then:
./install.sh

# Or manually:
cp -r a0-youtube/ /a0/usr/plugins/youtube/
python3 /a0/usr/plugins/youtube/initialize.py
touch /a0/usr/plugins/youtube/.toggle-1
```

## Configuration

### Option A: API Key Only (Read-Only)

1. Go to Google Cloud Console > APIs & Services > Credentials
2. Create an API Key
3. Enable YouTube Data API v3 for the key
4. Open Agent Zero WebUI > Settings > External Services > YouTube
5. Paste the API key and save

This enables search and read-only operations.

### Option B: Full OAuth (Recommended)

1. Go to Google Cloud Console > APIs & Services > Credentials
2. Create OAuth 2.0 Client ID (Desktop app type)
3. Download the credentials.json file
4. Enable YouTube Data API v3
5. Open Agent Zero WebUI > Settings > External Services > YouTube
6. Paste credentials.json contents and click "Upload Credentials"
7. Click "Get Authorization URL" — open the URL in your browser
8. Authorize the app and copy the authorization code
9. Paste the code and click "Submit Code"

This enables all features including uploads, comments, and management.

## First Use

Ask the agent:
> "Search YouTube for machine learning tutorials"

> "Show me my YouTube channel stats"

> "Get the transcript for https://www.youtube.com/watch?v=VIDEO_ID"

> "Upload /tmp/video.mp4 to YouTube as a private video titled 'My Video'"
