from helpers.tool import Tool, Response


class YoutubePlaylist(Tool):
    """Manage YouTube playlists: list, create, add videos, remove videos."""

    async def execute(self, **kwargs) -> Response:
        action = self.args.get("action", "list")
        playlist_id = self.args.get("playlist_id", "")
        video_id = self.args.get("video_id", "")
        playlist_item_id = self.args.get("playlist_item_id", "")
        title = self.args.get("title", "")
        description = self.args.get("description", "")
        privacy_status = self.args.get("privacy_status", "private")
        channel_id = self.args.get("channel_id", "")
        max_results = int(self.args.get("max_results", "25"))

        from usr.plugins.youtube.helpers.youtube_auth import get_youtube_config
        config = get_youtube_config(self.agent)

        from usr.plugins.youtube.helpers.youtube_client import YouTubeClient
        client = YouTubeClient(config)

        try:
            if action == "list":
                self.set_progress("Fetching playlists...")
                playlists = await client.list_playlists(
                    channel_id=channel_id or None,
                    max_results=max_results,
                )
                if not playlists:
                    return Response(message="No playlists found.", break_loop=False)

                from usr.plugins.youtube.helpers.sanitize import format_playlist
                lines = [f"Playlists ({len(playlists)}):\n"]
                for pl in playlists:
                    lines.append(format_playlist(pl))
                    lines.append(f"  [Playlist ID: {pl.get('id', '')}]")
                    lines.append("")

                return Response(message="\n".join(lines), break_loop=False)

            elif action == "create":
                if not title:
                    return Response(
                        message="Error: 'title' is required to create a playlist.",
                        break_loop=False,
                    )
                if privacy_status not in ("private", "public", "unlisted"):
                    return Response(
                        message="Error: 'privacy_status' must be 'private', 'public', or 'unlisted'.",
                        break_loop=False,
                    )

                from usr.plugins.youtube.helpers.sanitize import sanitize_text
                title = sanitize_text(title, 150)
                description = sanitize_text(description, 5000)

                self.set_progress(f"Creating playlist: {title}...")
                result = await client.create_playlist(
                    title=title,
                    description=description,
                    privacy_status=privacy_status,
                )
                if result.get("error"):
                    return Response(
                        message=f"Error creating playlist: {result.get('error')}",
                        break_loop=False,
                    )
                new_id = result.get("id", "unknown")
                return Response(
                    message=(
                        f"Playlist created successfully.\n"
                        f"Title: {title}\n"
                        f"Playlist ID: {new_id}\n"
                        f"URL: https://www.youtube.com/playlist?list={new_id}"
                    ),
                    break_loop=False,
                )

            elif action == "add_video":
                if not playlist_id:
                    return Response(
                        message="Error: 'playlist_id' is required.",
                        break_loop=False,
                    )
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

                self.set_progress("Adding video to playlist...")
                result = await client.add_to_playlist(playlist_id, video_id)
                if result.get("error"):
                    return Response(
                        message=f"Error adding to playlist: {result.get('error')}",
                        break_loop=False,
                    )
                return Response(
                    message=f"Video {video_id} added to playlist {playlist_id}.",
                    break_loop=False,
                )

            elif action == "remove_video":
                item_id = playlist_item_id or self.args.get("item_id", "")
                if not item_id:
                    return Response(
                        message="Error: 'playlist_item_id' is required to remove a video from a playlist.",
                        break_loop=False,
                    )

                self.set_progress("Removing video from playlist...")
                result = await client.remove_from_playlist(item_id)
                if result.get("error"):
                    return Response(
                        message=f"Error removing from playlist: {result.get('error')}",
                        break_loop=False,
                    )
                return Response(
                    message=f"Item {item_id} removed from playlist.",
                    break_loop=False,
                )

            else:
                return Response(
                    message=f"Error: Unknown action '{action}'. Use: list, create, add_video, remove_video.",
                    break_loop=False,
                )
        except ValueError as e:
            return Response(message=f"Validation error: {type(e).__name__}", break_loop=False)
        except Exception as e:
            return Response(
                message=f"Playlist operation failed: {type(e).__name__}",
                break_loop=False,
            )
        finally:
            await client.close()
