## youtube_search
Search YouTube for videos, channels, or playlists.

**Arguments:**
- **query** (string, required): Search query
- **type** (string): "video" (default), "channel", or "playlist"
- **max_results** (integer): Number of results (1-50, default 10)
- **order** (string): "relevance" (default), "date", "rating", "viewCount", "title"
- **region_code** (string): ISO region code (e.g., "US", "GB", "DE")

**Examples:**

Search for videos:
~~~json
{"query": "python machine learning tutorial", "type": "video", "max_results": 5}
~~~

Search for channels:
~~~json
{"query": "tech review channels", "type": "channel", "max_results": 5}
~~~

Search by view count:
~~~json
{"query": "cooking recipes", "order": "viewCount", "max_results": 10}
~~~

Search recent uploads:
~~~json
{"query": "AI news 2024", "order": "date", "max_results": 5}
~~~
