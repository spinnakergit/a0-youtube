---
name: "youtube-manage"
description: "Manage your YouTube channel: update videos, check analytics, manage playlists, and monitor channel performance."
version: "1.0.0"
author: "AgentZero YouTube Plugin"
license: "MIT"
tags: ["youtube", "manage", "channel", "analytics", "update"]
triggers:
  - "manage youtube"
  - "youtube channel"
  - "channel stats"
  - "update video"
  - "my youtube"
  - "youtube dashboard"
  - "check my channel"
allowed_tools:
  - youtube_manage
  - youtube_analytics
  - youtube_read
  - youtube_playlist
metadata:
  complexity: "intermediate"
  category: "management"
---

# YouTube Channel Management Skill

Monitor and manage your YouTube channel and content.

## Workflow

### Step 1: Check Channel Overview
```json
{"tool": "youtube_read", "args": {"action": "my_channel"}}
```

### Step 2: Get Channel Statistics
```json
{"tool": "youtube_analytics", "args": {"action": "channel_stats"}}
```

### Step 3: Review Recent Videos
```json
{"tool": "youtube_read", "args": {"action": "my_videos", "max_results": 10}}
```

### Step 4: Check Video Performance
```json
{"tool": "youtube_analytics", "args": {"action": "video_stats", "video_id": "VIDEO_ID"}}
```

### Step 5: Update Video Metadata
```json
{"tool": "youtube_manage", "args": {"action": "update_video", "video_id": "VIDEO_ID", "title": "Better Title", "tags": "new,relevant,tags"}}
```

### Step 6: Organize into Playlists
```json
{"tool": "youtube_playlist", "args": {"action": "list"}}
```

## Management Tasks

| Task | Tool | Action |
|------|------|--------|
| View channel info | youtube_read | my_channel |
| Channel analytics | youtube_analytics | channel_stats |
| Video performance | youtube_analytics | video_stats |
| Update metadata | youtube_manage | update_video |
| Change privacy | youtube_manage | update_video |
| Remove video | youtube_manage | remove_video |
| Set thumbnail | youtube_manage | set_thumbnail |

## Tips
- Check analytics regularly to understand what content performs best
- Update video titles and descriptions for better SEO
- Use playlists to group related content
- Keep private videos organized for future publishing
