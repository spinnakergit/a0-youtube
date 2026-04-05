from helpers.tool import Tool, Response


class YoutubeAnalytics(Tool):
    """Get YouTube analytics: video stats, channel stats."""

    async def execute(self, **kwargs) -> Response:
        action = self.args.get("action", "video_stats")
        video_id = self.args.get("video_id", "")
        channel_id = self.args.get("channel_id", "")

        from usr.plugins.youtube.helpers.youtube_auth import get_youtube_config
        config = get_youtube_config(self.agent)

        from usr.plugins.youtube.helpers.youtube_client import YouTubeClient
        client = YouTubeClient(config)

        try:
            if action == "video_stats":
                if not video_id:
                    return Response(
                        message="Error: 'video_id' is required for video_stats.",
                        break_loop=False,
                    )
                from usr.plugins.youtube.helpers.sanitize import extract_video_id, _human_number, _human_duration
                try:
                    video_id = extract_video_id(video_id)
                except ValueError as e:
                    return Response(message=f"Validation error: {type(e).__name__}", break_loop=False)

                self.set_progress(f"Fetching stats for video {video_id}...")
                video = await client.get_video_stats(video_id)
                if not video:
                    return Response(
                        message=f"Video {video_id} not found.",
                        break_loop=False,
                    )

                snippet = video.get("snippet", {})
                stats = video.get("statistics", {})
                content = video.get("contentDetails", {})

                title = snippet.get("title", "Untitled")
                duration = _human_duration(content.get("duration", ""))

                lines = [f"Statistics for: **{title}**\n"]
                lines.append(f"  Video ID: {video_id}")
                lines.append(f"  Duration: {duration}")
                lines.append(f"  Views: {_human_number(stats.get('viewCount', 0))}")
                lines.append(f"  Likes: {_human_number(stats.get('likeCount', 0))}")
                lines.append(f"  Comments: {_human_number(stats.get('commentCount', 0))}")
                lines.append(f"  Favorites: {_human_number(stats.get('favoriteCount', 0))}")
                lines.append(f"  Published: {snippet.get('publishedAt', 'N/A')[:10]}")
                lines.append(f"  URL: https://www.youtube.com/watch?v={video_id}")

                return Response(message="\n".join(lines), break_loop=False)

            elif action == "channel_stats":
                self.set_progress("Fetching channel stats...")
                channel = await client.get_channel_stats(
                    channel_id=channel_id or None,
                )
                if not channel:
                    return Response(
                        message="Channel not found.",
                        break_loop=False,
                    )

                from usr.plugins.youtube.helpers.sanitize import _human_number

                snippet = channel.get("snippet", {})
                stats = channel.get("statistics", {})

                title = snippet.get("title", "Unknown")
                custom_url = snippet.get("customUrl", "")
                ch_id = channel.get("id", "")

                lines = [f"Channel Statistics: **{title}**\n"]
                if custom_url:
                    lines.append(f"  URL: https://www.youtube.com/{custom_url}")
                elif ch_id:
                    lines.append(f"  URL: https://www.youtube.com/channel/{ch_id}")

                lines.append(f"  Channel ID: {ch_id}")
                lines.append(f"  Subscribers: {_human_number(stats.get('subscriberCount', 0))}")

                hidden_sub = stats.get("hiddenSubscriberCount", False)
                if hidden_sub:
                    lines.append("  (Subscriber count is hidden)")

                lines.append(f"  Total Videos: {_human_number(stats.get('videoCount', 0))}")
                lines.append(f"  Total Views: {_human_number(stats.get('viewCount', 0))}")
                lines.append(f"  Created: {snippet.get('publishedAt', 'N/A')[:10]}")

                return Response(message="\n".join(lines), break_loop=False)

            else:
                return Response(
                    message=f"Error: Unknown action '{action}'. Use: video_stats, channel_stats.",
                    break_loop=False,
                )
        except ValueError as e:
            return Response(message=f"Validation error: {type(e).__name__}", break_loop=False)
        except Exception as e:
            return Response(
                message=f"Analytics failed: {type(e).__name__}",
                break_loop=False,
            )
        finally:
            await client.close()
