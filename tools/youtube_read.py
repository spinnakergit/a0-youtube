from helpers.tool import Tool, Response


class YoutubeRead(Tool):
    """Read video details, channel info, and subscriptions from YouTube."""

    async def execute(self, **kwargs) -> Response:
        action = self.args.get("action", "video")
        video_id = self.args.get("video_id", "")
        channel_id = self.args.get("channel_id", "")
        max_results = int(self.args.get("max_results", "10"))

        from usr.plugins.youtube.helpers.youtube_auth import get_youtube_config
        config = get_youtube_config(self.agent)

        from usr.plugins.youtube.helpers.youtube_client import YouTubeClient
        client = YouTubeClient(config)

        try:
            if action == "video":
                if not video_id:
                    return Response(
                        message="Error: 'video_id' is required. Provide a video ID or YouTube URL.",
                        break_loop=False,
                    )
                from usr.plugins.youtube.helpers.sanitize import extract_video_id
                try:
                    video_id = extract_video_id(video_id)
                except ValueError as e:
                    return Response(message=f"Validation error: {type(e).__name__}", break_loop=False)

                self.set_progress("Fetching video details...")
                video = await client.get_video(video_id)
                if not video:
                    return Response(message=f"Video {video_id} not found.", break_loop=False)

                from usr.plugins.youtube.helpers.sanitize import format_video
                return Response(message=format_video(video), break_loop=False)

            elif action == "channel":
                if not channel_id:
                    return Response(
                        message="Error: 'channel_id' is required for action 'channel'.",
                        break_loop=False,
                    )
                from usr.plugins.youtube.helpers.sanitize import validate_channel_id
                try:
                    channel_id = validate_channel_id(channel_id)
                except ValueError as e:
                    return Response(message=f"Validation error: {type(e).__name__}", break_loop=False)

                self.set_progress(f"Fetching channel {channel_id}...")
                channel = await client.get_channel(channel_id)
                if not channel:
                    return Response(message=f"Channel {channel_id} not found.", break_loop=False)

                from usr.plugins.youtube.helpers.sanitize import format_channel
                return Response(message=format_channel(channel), break_loop=False)

            elif action == "my_channel":
                self.set_progress("Fetching your channel info...")
                channel = await client.get_my_channel()
                if not channel:
                    return Response(
                        message="No channel found for the authenticated account.",
                        break_loop=False,
                    )
                from usr.plugins.youtube.helpers.sanitize import format_channel
                return Response(message=format_channel(channel), break_loop=False)

            elif action == "my_videos":
                self.set_progress("Fetching your uploaded videos...")
                videos = await client.list_videos(max_results=max_results)
                if not videos:
                    return Response(message="No uploaded videos found.", break_loop=False)

                from usr.plugins.youtube.helpers.sanitize import format_videos
                return Response(
                    message=f"Your uploaded videos ({len(videos)}):\n\n{format_videos(videos)}",
                    break_loop=False,
                )

            elif action == "subscriptions":
                self.set_progress("Fetching subscriptions...")
                subs = await client.list_subscriptions(max_results=max_results)
                if not subs:
                    return Response(message="No subscriptions found.", break_loop=False)

                lines = [f"Subscriptions ({len(subs)}):\n"]
                for i, sub in enumerate(subs, 1):
                    snippet = sub.get("snippet", {})
                    title = snippet.get("title", "Unknown")
                    channel_id_sub = snippet.get("resourceId", {}).get("channelId", "")
                    description = snippet.get("description", "")
                    if len(description) > 100:
                        description = description[:100] + "..."
                    lines.append(f"{i}. **{title}**")
                    if channel_id_sub:
                        lines.append(f"   https://www.youtube.com/channel/{channel_id_sub}")
                    if description:
                        lines.append(f"   {description}")
                return Response(message="\n".join(lines), break_loop=False)

            else:
                return Response(
                    message=(
                        f"Error: Unknown action '{action}'. "
                        "Use: video, channel, my_channel, my_videos, subscriptions."
                    ),
                    break_loop=False,
                )
        except ValueError as e:
            return Response(message=f"Validation error: {type(e).__name__}", break_loop=False)
        except Exception as e:
            return Response(
                message=f"Read failed: {type(e).__name__}",
                break_loop=False,
            )
        finally:
            await client.close()
