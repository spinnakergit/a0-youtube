---
name: "youtube-engage"
description: "Engage with YouTube content: comment on videos, reply to comments, manage playlists, and interact with the community."
version: "1.0.0"
author: "AgentZero YouTube Plugin"
license: "MIT"
tags: ["youtube", "comment", "engage", "playlist", "community"]
triggers:
  - "comment on youtube"
  - "youtube comment"
  - "reply to comment"
  - "create playlist"
  - "manage playlist"
  - "youtube playlist"
allowed_tools:
  - youtube_comment
  - youtube_playlist
  - youtube_read
metadata:
  complexity: "basic"
  category: "engagement"
---

# YouTube Engagement Skill

Interact with YouTube content through comments and playlists.

## Workflow

### Comment on a Video
```json
{"tool": "youtube_comment", "args": {"action": "add", "video_id": "VIDEO_ID", "text": "Great video! Very informative."}}
```

### Read Comments First
```json
{"tool": "youtube_comment", "args": {"action": "list", "video_id": "VIDEO_ID", "max_results": 10}}
```

### Reply to a Comment
```json
{"tool": "youtube_comment", "args": {"action": "reply", "comment_id": "COMMENT_ID", "text": "Thanks for your feedback!"}}
```

### Create a Curated Playlist
```json
{"tool": "youtube_playlist", "args": {"action": "create", "title": "Best Python Tutorials", "description": "Curated list of top Python tutorials"}}
```

### Add Videos to Playlist
```json
{"tool": "youtube_playlist", "args": {"action": "add_video", "playlist_id": "PLAYLIST_ID", "video_id": "VIDEO_ID"}}
```

## Tips
- Read existing comments before adding new ones to avoid duplicates
- Keep comments constructive and relevant
- Use playlists to organize research topics or curate content
- Comment IDs are needed for replies and deletions
