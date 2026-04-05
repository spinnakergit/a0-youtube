---
name: "youtube-upload"
description: "Upload videos to YouTube with metadata, tags, and privacy settings. Set thumbnails and organize into playlists."
version: "1.0.0"
author: "AgentZero YouTube Plugin"
license: "MIT"
tags: ["youtube", "upload", "video", "publish"]
triggers:
  - "upload video"
  - "upload to youtube"
  - "publish video"
  - "post video"
  - "upload this video"
allowed_tools:
  - youtube_upload
  - youtube_manage
  - youtube_playlist
metadata:
  complexity: "intermediate"
  category: "content"
---

# YouTube Upload Skill

Upload videos to YouTube with full metadata control.

## Workflow

### Step 1: Upload the Video
```json
{"tool": "youtube_upload", "args": {"file_path": "/tmp/video.mp4", "title": "My Video Title", "description": "Video description here", "tags": "tag1,tag2,tag3", "privacy_status": "private"}}
```

### Step 2: Set Custom Thumbnail (Optional)
```json
{"tool": "youtube_manage", "args": {"action": "set_thumbnail", "video_id": "VIDEO_ID", "file_path": "/tmp/thumbnail.jpg"}}
```

### Step 3: Add to Playlist (Optional)
```json
{"tool": "youtube_playlist", "args": {"action": "add_video", "playlist_id": "PLAYLIST_ID", "video_id": "VIDEO_ID"}}
```

### Step 4: Make Public When Ready
```json
{"tool": "youtube_manage", "args": {"action": "update_video", "video_id": "VIDEO_ID", "privacy_status": "public"}}
```

## Tips
- Always upload as private first, then make public after verification
- Category IDs: 22=People & Blogs, 27=Education, 28=Science & Tech, 10=Music
- Tags help discoverability; use relevant, specific tags
- Thumbnail must be an image file (JPG/PNG)
