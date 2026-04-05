from helpers.tool import Tool, Response


class YoutubeManage(Tool):
    """Manage YouTube videos: update metadata, remove, set thumbnail."""

    async def execute(self, **kwargs) -> Response:
        action = self.args.get("action", "update_video")
        video_id = self.args.get("video_id", "")
        title = self.args.get("title", "")
        description = self.args.get("description", "")
        tags = self.args.get("tags", "")
        privacy_status = self.args.get("privacy_status", "")
        category_id = self.args.get("category_id", "")
        file_path = self.args.get("file_path", "")

        if not video_id:
            return Response(
                message="Error: 'video_id' is required.",
                break_loop=False,
            )

        from usr.plugins.youtube.helpers.sanitize import extract_video_id
        try:
            video_id = extract_video_id(video_id)
        except ValueError as e:
            return Response(message=f"Validation error: {type(e).__name__}", break_loop=False)

        from usr.plugins.youtube.helpers.youtube_auth import get_youtube_config
        config = get_youtube_config(self.agent)

        from usr.plugins.youtube.helpers.youtube_client import YouTubeClient
        client = YouTubeClient(config)

        try:
            if action == "update_video":
                from usr.plugins.youtube.helpers.sanitize import sanitize_text, sanitize_tags

                update_title = sanitize_text(title, 100) if title else None
                update_desc = sanitize_text(description, 5000) if description else None
                update_tags = sanitize_tags(tags) if tags else None
                update_privacy = privacy_status if privacy_status in ("private", "public", "unlisted") else None
                update_category = category_id if category_id else None

                if not any([update_title, update_desc, update_tags, update_privacy, update_category]):
                    return Response(
                        message="Error: At least one field to update is required (title, description, tags, privacy_status, category_id).",
                        break_loop=False,
                    )

                self.set_progress(f"Updating video {video_id}...")
                result = await client.update_video(
                    video_id=video_id,
                    title=update_title,
                    description=update_desc,
                    tags=update_tags,
                    privacy_status=update_privacy,
                    category_id=update_category,
                )
                if result.get("error"):
                    return Response(
                        message=f"Error updating video: {result.get('error')}",
                        break_loop=False,
                    )

                updated_title = result.get("snippet", {}).get("title", "")
                return Response(
                    message=(
                        f"Video {video_id} updated successfully.\n"
                        f"Title: {updated_title}\n"
                        f"URL: https://www.youtube.com/watch?v={video_id}"
                    ),
                    break_loop=False,
                )

            elif action in ("remove_video", "delete_video"):
                self.set_progress(f"Removing video {video_id}...")
                result = await client.delete_video(video_id)
                if result.get("error"):
                    return Response(
                        message=f"Error removing video: {result.get('error')}",
                        break_loop=False,
                    )
                return Response(
                    message=f"Video {video_id} removed successfully.",
                    break_loop=False,
                )

            elif action == "set_thumbnail":
                if not file_path:
                    return Response(
                        message="Error: 'file_path' is required to set a thumbnail.",
                        break_loop=False,
                    )
                import os
                if not os.path.isfile(file_path):
                    return Response(
                        message=f"Error: Thumbnail file not found at '{file_path}'.",
                        break_loop=False,
                    )

                self.set_progress(f"Setting thumbnail for {video_id}...")
                result = await client.set_thumbnail(video_id, file_path)
                if result.get("error"):
                    return Response(
                        message=f"Error setting thumbnail: {result.get('error')}",
                        break_loop=False,
                    )
                return Response(
                    message=f"Thumbnail set for video {video_id}.",
                    break_loop=False,
                )

            else:
                return Response(
                    message=f"Error: Unknown action '{action}'. Use: update_video, delete_video, set_thumbnail.",
                    break_loop=False,
                )
        except ValueError as e:
            return Response(message=f"Validation error: {type(e).__name__}", break_loop=False)
        except Exception as e:
            return Response(
                message=f"Manage operation failed: {type(e).__name__}",
                break_loop=False,
            )
        finally:
            await client.close()
