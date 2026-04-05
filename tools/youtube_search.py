from helpers.tool import Tool, Response


class YoutubeSearch(Tool):
    """Search YouTube for videos, channels, or playlists."""

    async def execute(self, **kwargs) -> Response:
        query = self.args.get("query", "")
        search_type = self.args.get("type", "video")
        max_results = int(self.args.get("max_results", "10"))
        order = self.args.get("order", "relevance")
        region_code = self.args.get("region_code", "")

        if not query:
            return Response(
                message="Error: 'query' is required for search.",
                break_loop=False,
            )

        if search_type not in ("video", "channel", "playlist"):
            return Response(
                message="Error: 'type' must be 'video', 'channel', or 'playlist'.",
                break_loop=False,
            )

        if order not in ("relevance", "date", "rating", "viewCount", "title"):
            return Response(
                message="Error: 'order' must be one of: relevance, date, rating, viewCount, title.",
                break_loop=False,
            )

        max_results = max(1, min(max_results, 50))

        from usr.plugins.youtube.helpers.youtube_auth import get_youtube_config
        config = get_youtube_config(self.agent)

        from usr.plugins.youtube.helpers.youtube_client import YouTubeClient
        client = YouTubeClient(config)

        try:
            self.set_progress(f"Searching YouTube for '{query}'...")
            results = await client.search(
                query=query,
                search_type=search_type,
                max_results=max_results,
                order=order,
                region_code=region_code or None,
            )

            if not results:
                return Response(
                    message=f"No {search_type} results found for '{query}'.",
                    break_loop=False,
                )

            lines = [f"YouTube search results for '{query}' ({len(results)} {search_type}s):\n"]
            for i, item in enumerate(results, 1):
                snippet = item.get("snippet", {})
                item_id = item.get("id", {})
                title = snippet.get("title", "Untitled")
                channel = snippet.get("channelTitle", "Unknown")
                published = snippet.get("publishedAt", "")[:10]
                description = snippet.get("description", "")
                if len(description) > 150:
                    description = description[:150] + "..."

                lines.append(f"{i}. **{title}**")
                lines.append(f"   Channel: {channel} | Published: {published}")

                if search_type == "video":
                    vid = item_id.get("videoId", "") if isinstance(item_id, dict) else ""
                    if vid:
                        lines.append(f"   URL: https://www.youtube.com/watch?v={vid}")
                elif search_type == "channel":
                    cid = item_id.get("channelId", "") if isinstance(item_id, dict) else ""
                    if cid:
                        lines.append(f"   URL: https://www.youtube.com/channel/{cid}")
                elif search_type == "playlist":
                    pid = item_id.get("playlistId", "") if isinstance(item_id, dict) else ""
                    if pid:
                        lines.append(f"   URL: https://www.youtube.com/playlist?list={pid}")

                if description:
                    lines.append(f"   {description}")
                lines.append("")

            return Response(message="\n".join(lines), break_loop=False)
        except Exception as e:
            return Response(
                message=f"Search failed: {type(e).__name__}",
                break_loop=False,
            )
        finally:
            await client.close()
