# YouTube Integration Plugin — Setup Guide

## Google Cloud Project Setup

### 1. Create or Select a Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Note the project ID

### 2. Enable the YouTube Data API v3

1. Go to APIs & Services > Library
2. Search for "YouTube Data API v3"
3. Click "Enable"

### 3. Create OAuth 2.0 Credentials

1. Go to APIs & Services > Credentials
2. Click "Create Credentials" > "OAuth 2.0 Client ID"
3. If prompted, configure the OAuth consent screen:
   - App type: External (or Internal for Google Workspace)
   - App name: "Agent Zero YouTube Plugin"
   - Add your email as a test user
4. Application type: "Desktop app"
5. Name: "Agent Zero"
6. Click "Create"
7. Download the JSON file (credentials.json)

### 4. (Optional) Create an API Key

For read-only public operations without OAuth:
1. Go to APIs & Services > Credentials
2. Click "Create Credentials" > "API Key"
3. Restrict the key to YouTube Data API v3

## Plugin Configuration

### OAuth Scopes

The plugin requests these scopes:
- `youtube` — Full YouTube account access
- `youtube.upload` — Upload videos
- `youtube.force-ssl` — Read/write via SSL
- `youtube.readonly` — Read-only access

### File Locations

| File | Location | Purpose |
|------|----------|---------|
| credentials.json | `data/credentials.json` | OAuth client credentials |
| token.json | `data/token.json` | OAuth access/refresh tokens |
| config.json | Plugin root | Plugin settings |
| usage.json | `data/usage.json` | Monthly usage tracking |

### Security

- All credential files are stored with 0o600 permissions (owner read/write only)
- Token refresh is automatic
- credentials.json and token.json are excluded from git via .gitignore
- All API endpoints require CSRF tokens

## Troubleshooting

### "Not authenticated" Error
- Re-run the OAuth flow via plugin settings
- Check that credentials.json is valid
- Ensure the YouTube Data API v3 is enabled

### "Quota exceeded" Error
- YouTube Data API has a default quota of 10,000 units/day
- Uploads cost 1,600 units each
- Most read operations cost 1-3 units
- Check usage at Google Cloud Console > APIs & Services > Dashboard

### "Access Not Configured" Error
- Enable the YouTube Data API v3 in your Google Cloud project
- Wait a few minutes for the change to propagate

### OAuth Consent Screen Issues
- Add your email as a test user if using External app type
- For production use, submit the app for verification
