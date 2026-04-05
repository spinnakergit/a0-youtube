## youtube_upload
Upload a video to YouTube with title, description, tags, and privacy settings.

**Arguments:**
- **file_path** (string, required): Path to the video file on the local filesystem
- **title** (string, required): Video title (max 100 characters)
- **description** (string): Video description (max 5000 characters)
- **tags** (string): Comma-separated tags
- **privacy_status** (string): "private" (default), "unlisted", or "public"
- **category_id** (string): YouTube category ID (default "22" = People & Blogs)

**Examples:**

Upload a private video:
~~~json
{"file_path": "/tmp/my_video.mp4", "title": "My Video", "description": "A test upload", "tags": "test,demo", "privacy_status": "private"}
~~~

Upload a public video with category:
~~~json
{"file_path": "/tmp/tutorial.mp4", "title": "Python Tutorial", "description": "Learn Python basics", "tags": "python,tutorial,coding", "privacy_status": "public", "category_id": "27"}
~~~
