## youtube_playlist
Manage YouTube playlists: list, create, add videos, remove videos.

**Arguments:**
- **action** (string): "list", "create", "add_video", "remove_video"
- **playlist_id** (string): Playlist ID (for "add_video")
- **video_id** (string): Video ID or URL (for "add_video")
- **playlist_item_id** (string): Playlist item ID (for "remove_video")
- **title** (string): Playlist title (for "create")
- **description** (string): Playlist description (for "create")
- **privacy_status** (string): "private" (default), "unlisted", "public" (for "create")
- **channel_id** (string): Channel ID to list playlists for (optional, defaults to your channel)
- **max_results** (integer): Number of playlists to list (default 25)

**Examples:**

List my playlists:
~~~json
{"action": "list"}
~~~

Create a playlist:
~~~json
{"action": "create", "title": "My Favorites", "description": "Videos I love", "privacy_status": "private"}
~~~

Add video to playlist:
~~~json
{"action": "add_video", "playlist_id": "PLxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx", "video_id": "dQw4w9WgXcQ"}
~~~

Remove video from playlist:
~~~json
{"action": "remove_video", "playlist_item_id": "UExxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"}
~~~
