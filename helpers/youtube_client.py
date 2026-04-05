"""YouTube Data API v3 client with async wrappers.

Uses google-api-python-client (sync) wrapped in asyncio.run_in_executor
for async compatibility with the Agent Zero tool framework.
"""

import asyncio
import logging
from functools import partial

logger = logging.getLogger("youtube_client")


class YouTubeClient:
    """Async YouTube Data API v3 client."""

    def __init__(self, config: dict):
        self.config = config
        self._service = None
        self._key_service = None

    @classmethod
    def from_config(cls, agent=None):
        """Factory: create client from A0 plugin config."""
        from usr.plugins.youtube.helpers.youtube_auth import get_youtube_config
        config = get_youtube_config(agent)
        return cls(config)

    def _get_service(self):
        """Get or create the authenticated YouTube API service."""
        if self._service is None:
            from usr.plugins.youtube.helpers.youtube_auth import build_service
            self._service = build_service(self.config)
        return self._service

    def _get_key_service(self):
        """Get or create the API-key-only YouTube service (public reads)."""
        if self._key_service is None:
            from usr.plugins.youtube.helpers.youtube_auth import build_service_with_key
            self._key_service = build_service_with_key(self.config)
        return self._key_service

    async def _run(self, func, *args, **kwargs):
        """Run a sync function in a thread executor."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, partial(func, *args, **kwargs))

    async def close(self):
        """Clean up resources."""
        self._service = None
        self._key_service = None

    # ------------------------------------------------------------------
    # Video Operations
    # ------------------------------------------------------------------

    async def get_video(self, video_id: str, parts: str = "snippet,statistics,contentDetails") -> dict:
        """Get video details by ID."""
        def _get():
            svc = self._get_service()
            resp = svc.videos().list(part=parts, id=video_id).execute()
            items = resp.get("items", [])
            return items[0] if items else {}
        return await self._run(_get)

    async def list_videos(self, channel_id: str = None, max_results: int = 10,
                          order: str = "date", parts: str = "snippet,statistics") -> list:
        """List videos from a channel or the authenticated user's channel."""
        def _list():
            svc = self._get_service()
            if channel_id:
                # Search for videos on a channel
                resp = svc.search().list(
                    part="id,snippet",
                    channelId=channel_id,
                    type="video",
                    order=order,
                    maxResults=min(max_results, 50),
                ).execute()
            else:
                # List authenticated user's uploaded videos
                channels_resp = svc.channels().list(
                    part="contentDetails", mine=True,
                ).execute()
                items = channels_resp.get("items", [])
                if not items:
                    return []
                uploads_id = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]
                resp = svc.playlistItems().list(
                    part="snippet",
                    playlistId=uploads_id,
                    maxResults=min(max_results, 50),
                ).execute()
            return resp.get("items", [])
        return await self._run(_list)

    async def upload_video(self, file_path: str, title: str, description: str = "",
                           tags: list = None, privacy_status: str = "private",
                           category_id: str = "22") -> dict:
        """Upload a video to YouTube.

        Args:
            file_path: Path to the video file.
            title: Video title.
            description: Video description.
            tags: List of tags.
            privacy_status: 'private', 'public', or 'unlisted'.
            category_id: YouTube category ID (default 22 = People & Blogs).

        Returns:
            Uploaded video resource dict.
        """
        def _upload():
            from googleapiclient.http import MediaFileUpload
            svc = self._get_service()
            body = {
                "snippet": {
                    "title": title,
                    "description": description,
                    "tags": tags or [],
                    "categoryId": category_id,
                },
                "status": {
                    "privacyStatus": privacy_status,
                },
            }
            media = MediaFileUpload(file_path, resumable=True,
                                    chunksize=10 * 1024 * 1024)
            request = svc.videos().insert(
                part="snippet,status",
                body=body,
                media_body=media,
            )
            response = None
            while response is None:
                _, response = request.next_chunk()
            return response
        result = await self._run(_upload)
        from usr.plugins.youtube.helpers.youtube_auth import increment_usage
        increment_usage(self.config, "uploads")
        return result

    async def update_video(self, video_id: str, title: str = None,
                           description: str = None, tags: list = None,
                           privacy_status: str = None,
                           category_id: str = None) -> dict:
        """Update video metadata."""
        def _update():
            svc = self._get_service()
            # Fetch current metadata first
            current = svc.videos().list(
                part="snippet,status", id=video_id,
            ).execute()
            items = current.get("items", [])
            if not items:
                return {"error": f"Video {video_id} not found."}

            video = items[0]
            snippet = video.get("snippet", {})
            status = video.get("status", {})

            if title is not None:
                snippet["title"] = title
            if description is not None:
                snippet["description"] = description
            if tags is not None:
                snippet["tags"] = tags
            if category_id is not None:
                snippet["categoryId"] = category_id
            if privacy_status is not None:
                status["privacyStatus"] = privacy_status

            body = {
                "id": video_id,
                "snippet": snippet,
                "status": status,
            }
            return svc.videos().update(
                part="snippet,status", body=body,
            ).execute()
        return await self._run(_update)

    async def delete_video(self, video_id: str) -> dict:
        """Delete a video."""
        def _delete():
            svc = self._get_service()
            svc.videos().delete(id=video_id).execute()
            return {"ok": True, "deleted": video_id}
        return await self._run(_delete)

    async def set_thumbnail(self, video_id: str, file_path: str) -> dict:
        """Set a custom thumbnail for a video."""
        def _set():
            from googleapiclient.http import MediaFileUpload
            svc = self._get_service()
            media = MediaFileUpload(file_path)
            return svc.thumbnails().set(
                videoId=video_id, media_body=media,
            ).execute()
        return await self._run(_set)

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    async def search(self, query: str, search_type: str = "video",
                     max_results: int = 10, order: str = "relevance",
                     region_code: str = None) -> list:
        """Search YouTube for videos, channels, or playlists."""
        def _search():
            try:
                svc = self._get_key_service()
            except Exception:
                svc = self._get_service()
            params = {
                "part": "id,snippet",
                "q": query,
                "type": search_type,
                "order": order,
                "maxResults": min(max_results, 50),
            }
            if region_code:
                params["regionCode"] = region_code
            elif self.config.get("region_code"):
                params["regionCode"] = self.config["region_code"]
            resp = svc.search().list(**params).execute()
            return resp.get("items", [])
        result = await self._run(_search)
        from usr.plugins.youtube.helpers.youtube_auth import increment_usage
        increment_usage(self.config, "searches")
        return result

    # ------------------------------------------------------------------
    # Comments
    # ------------------------------------------------------------------

    async def list_comments(self, video_id: str, max_results: int = 20,
                            order: str = "relevance") -> list:
        """List top-level comments on a video."""
        def _list():
            svc = self._get_service()
            resp = svc.commentThreads().list(
                part="snippet",
                videoId=video_id,
                order=order,
                maxResults=min(max_results, 100),
                textFormat="plainText",
            ).execute()
            return resp.get("items", [])
        return await self._run(_list)

    async def add_comment(self, video_id: str, text: str) -> dict:
        """Add a top-level comment to a video."""
        def _add():
            svc = self._get_service()
            body = {
                "snippet": {
                    "videoId": video_id,
                    "topLevelComment": {
                        "snippet": {
                            "textOriginal": text,
                        },
                    },
                },
            }
            result = svc.commentThreads().insert(
                part="snippet", body=body,
            ).execute()
            return result
        result = await self._run(_add)
        from usr.plugins.youtube.helpers.youtube_auth import increment_usage
        increment_usage(self.config, "comments")
        return result

    async def reply_comment(self, comment_id: str, text: str) -> dict:
        """Reply to an existing comment."""
        def _reply():
            svc = self._get_service()
            body = {
                "snippet": {
                    "parentId": comment_id,
                    "textOriginal": text,
                },
            }
            return svc.comments().insert(
                part="snippet", body=body,
            ).execute()
        result = await self._run(_reply)
        from usr.plugins.youtube.helpers.youtube_auth import increment_usage
        increment_usage(self.config, "comments")
        return result

    async def delete_comment(self, comment_id: str) -> dict:
        """Delete a comment."""
        def _delete():
            svc = self._get_service()
            svc.comments().delete(id=comment_id).execute()
            return {"ok": True, "deleted": comment_id}
        return await self._run(_delete)

    # ------------------------------------------------------------------
    # Playlists
    # ------------------------------------------------------------------

    async def list_playlists(self, channel_id: str = None,
                             max_results: int = 25) -> list:
        """List playlists for a channel or the authenticated user."""
        def _list():
            svc = self._get_service()
            params = {
                "part": "snippet,contentDetails",
                "maxResults": min(max_results, 50),
            }
            if channel_id:
                params["channelId"] = channel_id
            else:
                params["mine"] = True
            resp = svc.playlists().list(**params).execute()
            return resp.get("items", [])
        return await self._run(_list)

    async def create_playlist(self, title: str, description: str = "",
                              privacy_status: str = "private") -> dict:
        """Create a new playlist."""
        def _create():
            svc = self._get_service()
            body = {
                "snippet": {
                    "title": title,
                    "description": description,
                },
                "status": {
                    "privacyStatus": privacy_status,
                },
            }
            return svc.playlists().insert(
                part="snippet,status", body=body,
            ).execute()
        return await self._run(_create)

    async def add_to_playlist(self, playlist_id: str, video_id: str) -> dict:
        """Add a video to a playlist."""
        def _add():
            svc = self._get_service()
            body = {
                "snippet": {
                    "playlistId": playlist_id,
                    "resourceId": {
                        "kind": "youtube#video",
                        "videoId": video_id,
                    },
                },
            }
            return svc.playlistItems().insert(
                part="snippet", body=body,
            ).execute()
        return await self._run(_add)

    async def remove_from_playlist(self, playlist_item_id: str) -> dict:
        """Remove a video from a playlist by playlist item ID."""
        def _remove():
            svc = self._get_service()
            svc.playlistItems().delete(id=playlist_item_id).execute()
            return {"ok": True, "deleted": playlist_item_id}
        return await self._run(_remove)

    # ------------------------------------------------------------------
    # Channel
    # ------------------------------------------------------------------

    async def get_channel(self, channel_id: str,
                          parts: str = "snippet,statistics,contentDetails") -> dict:
        """Get channel details by ID."""
        def _get():
            svc = self._get_service()
            resp = svc.channels().list(
                part=parts, id=channel_id,
            ).execute()
            items = resp.get("items", [])
            return items[0] if items else {}
        return await self._run(_get)

    async def get_my_channel(self,
                             parts: str = "snippet,statistics,contentDetails") -> dict:
        """Get the authenticated user's channel."""
        def _get():
            svc = self._get_service()
            resp = svc.channels().list(
                part=parts, mine=True,
            ).execute()
            items = resp.get("items", [])
            return items[0] if items else {}
        return await self._run(_get)

    async def list_subscriptions(self, max_results: int = 25) -> list:
        """List the authenticated user's subscriptions."""
        def _list():
            svc = self._get_service()
            resp = svc.subscriptions().list(
                part="snippet",
                mine=True,
                maxResults=min(max_results, 50),
                order="alphabetical",
            ).execute()
            return resp.get("items", [])
        return await self._run(_list)

    # ------------------------------------------------------------------
    # Analytics / Statistics
    # ------------------------------------------------------------------

    async def get_video_stats(self, video_id: str) -> dict:
        """Get statistics for a video."""
        def _get():
            svc = self._get_service()
            resp = svc.videos().list(
                part="statistics,snippet,contentDetails",
                id=video_id,
            ).execute()
            items = resp.get("items", [])
            return items[0] if items else {}
        return await self._run(_get)

    async def get_channel_stats(self, channel_id: str = None) -> dict:
        """Get statistics for a channel. Defaults to authenticated user's channel."""
        def _get():
            svc = self._get_service()
            params = {"part": "snippet,statistics,contentDetails"}
            if channel_id:
                params["id"] = channel_id
            else:
                params["mine"] = True
            resp = svc.channels().list(**params).execute()
            items = resp.get("items", [])
            return items[0] if items else {}
        return await self._run(_get)
