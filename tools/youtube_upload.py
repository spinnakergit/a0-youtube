from helpers.tool import Tool, Response


class YoutubeUpload(Tool):
    """Upload a video to YouTube with title, description, tags, and privacy settings."""

    async def execute(self, **kwargs) -> Response:
        file_path = self.args.get("file_path", "")
        title = self.args.get("title", "")
        description = self.args.get("description", "")
        tags = self.args.get("tags", "")
        privacy_status = self.args.get("privacy_status", "private")
        category_id = self.args.get("category_id", "22")

        if not file_path:
            return Response(
                message="Error: 'file_path' is required. Provide the path to the video file.",
                break_loop=False,
            )
        if not title:
            return Response(
                message="Error: 'title' is required for the upload.",
                break_loop=False,
            )

        import os
        if not os.path.isfile(file_path):
            return Response(
                message=f"Error: File not found at '{file_path}'.",
                break_loop=False,
            )

        if privacy_status not in ("private", "public", "unlisted"):
            return Response(
                message="Error: 'privacy_status' must be 'private', 'public', or 'unlisted'.",
                break_loop=False,
            )

        from usr.plugins.youtube.helpers.sanitize import sanitize_text, sanitize_tags
        title = sanitize_text(title, 100)
        description = sanitize_text(description, 5000)
        tag_list = sanitize_tags(tags)

        from usr.plugins.youtube.helpers.youtube_auth import get_youtube_config
        config = get_youtube_config(self.agent)

        from usr.plugins.youtube.helpers.youtube_client import YouTubeClient
        client = YouTubeClient(config)

        try:
            self.set_progress(f"Uploading video: {title}...")
            result = await client.upload_video(
                file_path=file_path,
                title=title,
                description=description,
                tags=tag_list,
                privacy_status=privacy_status,
                category_id=category_id,
            )

            if result.get("error"):
                return Response(
                    message=f"Upload error: {result.get('error', 'Unknown error')}",
                    break_loop=False,
                )

            video_id = result.get("id", "unknown")
            url = f"https://www.youtube.com/watch?v={video_id}"
            return Response(
                message=(
                    f"Video uploaded successfully.\n"
                    f"Title: {title}\n"
                    f"Privacy: {privacy_status}\n"
                    f"Video ID: {video_id}\n"
                    f"URL: {url}"
                ),
                break_loop=False,
            )
        except Exception as e:
            return Response(
                message=f"Upload failed: {type(e).__name__}",
                break_loop=False,
            )
        finally:
            await client.close()
