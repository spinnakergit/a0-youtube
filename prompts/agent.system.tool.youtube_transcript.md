## youtube_transcript
Get video transcripts/captions from YouTube.

**Arguments:**
- **video_id** (string, required): Video ID or YouTube URL
- **language** (string): Language code (default "en"). Examples: "en", "es", "fr", "de", "ja"

**Examples:**

Get English transcript:
~~~json
{"video_id": "dQw4w9WgXcQ"}
~~~

Get transcript from URL:
~~~json
{"video_id": "https://www.youtube.com/watch?v=dQw4w9WgXcQ", "language": "en"}
~~~

Get Spanish transcript:
~~~json
{"video_id": "dQw4w9WgXcQ", "language": "es"}
~~~
