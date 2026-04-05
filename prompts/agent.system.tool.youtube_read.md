## youtube_read
Read video details, channel info, and subscriptions from YouTube.

**Arguments:**
- **action** (string): "video", "channel", "my_channel", "my_videos", "subscriptions"
- **video_id** (string): Video ID or YouTube URL (for action "video")
- **channel_id** (string): Channel ID starting with UC... (for action "channel")
- **max_results** (integer): Number of results (for list actions, default 10)

**Examples:**

Get video details:
~~~json
{"action": "video", "video_id": "dQw4w9WgXcQ"}
~~~

Get video from URL:
~~~json
{"action": "video", "video_id": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}
~~~

Get channel info:
~~~json
{"action": "channel", "channel_id": "UCxxxxxxxxxxxxxxxxxxxxxxxxx"}
~~~

Get my channel:
~~~json
{"action": "my_channel"}
~~~

List my uploaded videos:
~~~json
{"action": "my_videos", "max_results": 20}
~~~

List subscriptions:
~~~json
{"action": "subscriptions", "max_results": 25}
~~~
