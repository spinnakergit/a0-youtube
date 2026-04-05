## youtube_manage
Manage YouTube videos: update metadata, remove, set thumbnail.

**Arguments:**
- **action** (string): "update_video", "remove_video", "set_thumbnail"
- **video_id** (string, required): Video ID or YouTube URL
- **title** (string): New title (for "update_video")
- **description** (string): New description (for "update_video")
- **tags** (string): Comma-separated new tags (for "update_video")
- **privacy_status** (string): "private", "unlisted", "public" (for "update_video")
- **category_id** (string): New category ID (for "update_video")
- **file_path** (string): Path to thumbnail image (for "set_thumbnail")

**Examples:**

Update video title and description:
~~~json
{"action": "update_video", "video_id": "dQw4w9WgXcQ", "title": "Updated Title", "description": "New description"}
~~~

Make video public:
~~~json
{"action": "update_video", "video_id": "dQw4w9WgXcQ", "privacy_status": "public"}
~~~

Remove a video:
~~~json
{"action": "remove_video", "video_id": "dQw4w9WgXcQ"}
~~~

Set custom thumbnail:
~~~json
{"action": "set_thumbnail", "video_id": "dQw4w9WgXcQ", "file_path": "/tmp/thumbnail.jpg"}
~~~
