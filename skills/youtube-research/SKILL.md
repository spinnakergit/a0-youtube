---
name: "youtube-research"
description: "Search YouTube, analyze videos, get transcripts, and research channels. Find content and extract information."
version: "1.0.0"
author: "AgentZero YouTube Plugin"
license: "MIT"
tags: ["youtube", "search", "research", "transcript", "analyze"]
triggers:
  - "search youtube"
  - "find youtube video"
  - "youtube research"
  - "get transcript"
  - "video transcript"
  - "analyze youtube"
  - "youtube stats"
allowed_tools:
  - youtube_search
  - youtube_read
  - youtube_transcript
  - youtube_analytics
metadata:
  complexity: "intermediate"
  category: "research"
---

# YouTube Research Skill

Search, analyze, and extract information from YouTube content.

## Workflow

### Step 1: Search for Videos
```json
{"tool": "youtube_search", "args": {"query": "machine learning tutorial", "type": "video", "max_results": 10}}
```

### Step 2: Get Video Details
```json
{"tool": "youtube_read", "args": {"action": "video", "video_id": "VIDEO_ID"}}
```

### Step 3: Get Video Statistics
```json
{"tool": "youtube_analytics", "args": {"action": "video_stats", "video_id": "VIDEO_ID"}}
```

### Step 4: Get Transcript
```json
{"tool": "youtube_transcript", "args": {"video_id": "VIDEO_ID", "language": "en"}}
```

### Step 5: Analyze Channel
```json
{"tool": "youtube_analytics", "args": {"action": "channel_stats", "channel_id": "CHANNEL_ID"}}
```

## Common Research Patterns

| Task | Tool | Args |
|------|------|------|
| Find popular videos | youtube_search | `{"query": "topic", "order": "viewCount"}` |
| Find recent videos | youtube_search | `{"query": "topic", "order": "date"}` |
| Compare channels | youtube_analytics | `{"action": "channel_stats"}` for each |
| Extract video content | youtube_transcript | `{"video_id": "ID"}` |

## Tips
- Use `order: "viewCount"` to find the most popular videos on a topic
- Use `order: "date"` for the latest content
- Transcripts work best with videos that have captions enabled
- Channel stats show subscriber count, video count, and total views
