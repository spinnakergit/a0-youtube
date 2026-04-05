## YouTube Integration

Tools for uploading, searching, managing, and analyzing YouTube content via the YouTube Data API v3.

### Available Tools

**Content**: `youtube_upload`, `youtube_manage`, `youtube_transcript`
**Discovery**: `youtube_search`, `youtube_read`
**Engagement**: `youtube_comment`, `youtube_playlist`
**Analytics**: `youtube_analytics`

### Key Concepts

- **Video ID**: 11-character unique identifier (e.g., `dQw4w9WgXcQ`)
- **Channel ID**: Starts with `UC` followed by 22 characters
- **Playlist ID**: Starts with `PL` followed by alphanumeric characters
- **Privacy**: Videos can be `public`, `unlisted`, or `private`
- **Category ID**: Numeric category (22 = People & Blogs, 28 = Science & Tech, etc.)

### Authentication

Uses Google OAuth2 (credentials.json + token.json). An API key can be used for public read operations (search, video info) without full OAuth.

### Best Practices

- Use `youtube_search` to find videos before acting on them
- Always set appropriate privacy when uploading (default: private)
- Use `youtube_read` action `video` to get full details including stats
- Video IDs can be extracted from full YouTube URLs automatically
- Use `youtube_transcript` for getting video captions/subtitles
- Rate limits apply; the plugin handles them automatically
