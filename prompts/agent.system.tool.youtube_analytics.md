## youtube_analytics
Get YouTube analytics: video stats, channel stats.

**Arguments:**
- **action** (string): "video_stats" (default), "channel_stats"
- **video_id** (string): Video ID or URL (for "video_stats")
- **channel_id** (string): Channel ID (for "channel_stats", defaults to your channel)

**Examples:**

Get video statistics:
~~~json
{"action": "video_stats", "video_id": "dQw4w9WgXcQ"}
~~~

Get your channel statistics:
~~~json
{"action": "channel_stats"}
~~~

Get another channel's statistics:
~~~json
{"action": "channel_stats", "channel_id": "UCxxxxxxxxxxxxxxxxxxxxxxxxx"}
~~~
