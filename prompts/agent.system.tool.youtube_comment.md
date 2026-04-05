## youtube_comment
Manage comments on YouTube videos: list, add, reply, and remove.

**Arguments:**
- **action** (string): "list", "add", "reply", "remove"
- **video_id** (string): Video ID or URL (for "list" and "add")
- **comment_id** (string): Comment thread ID (for "reply" and "remove")
- **text** (string): Comment text (for "add" and "reply")
- **max_results** (integer): Number of comments to list (default 20)

**Examples:**

List comments on a video:
~~~json
{"action": "list", "video_id": "dQw4w9WgXcQ", "max_results": 10}
~~~

Add a comment:
~~~json
{"action": "add", "video_id": "dQw4w9WgXcQ", "text": "Great video!"}
~~~

Reply to a comment:
~~~json
{"action": "reply", "comment_id": "UgxxxxxxxxxxxxxxxxxxxxxxxxxAaABAg", "text": "Thanks for your comment!"}
~~~

Remove a comment:
~~~json
{"action": "remove", "comment_id": "UgxxxxxxxxxxxxxxxxxxxxxxxxxAaABAg"}
~~~
