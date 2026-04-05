from helpers.tool import Tool, Response


class YoutubeComment(Tool):
    """Manage comments on YouTube videos: list, add, reply, and remove."""

    async def execute(self, **kwargs) -> Response:
        action = self.args.get("action", "list")
        video_id = self.args.get("video_id", "")
        comment_id = self.args.get("comment_id", "")
        text = self.args.get("text", "")
        max_results = int(self.args.get("max_results", "20"))

        from usr.plugins.youtube.helpers.youtube_auth import get_youtube_config
        config = get_youtube_config(self.agent)

        from usr.plugins.youtube.helpers.youtube_client import YouTubeClient
        client = YouTubeClient(config)

        try:
            if action == "list":
                if not video_id:
                    return Response(
                        message="Error: 'video_id' is required to list comments.",
                        break_loop=False,
                    )
                from usr.plugins.youtube.helpers.sanitize import extract_video_id
                try:
                    video_id = extract_video_id(video_id)
                except ValueError as e:
                    return Response(message=f"Validation error: {type(e).__name__}", break_loop=False)

                self.set_progress("Fetching comments...")
                comments = await client.list_comments(video_id, max_results=max_results)
                if not comments:
                    return Response(
                        message=f"No comments found on video {video_id}.",
                        break_loop=False,
                    )

                from usr.plugins.youtube.helpers.sanitize import format_comment
                lines = [f"Comments on video {video_id} ({len(comments)}):\n"]
                for comment in comments:
                    lines.append(format_comment(comment))
                    comment_thread_id = comment.get("id", "")
                    if comment_thread_id:
                        lines.append(f"  [Comment ID: {comment_thread_id}]")
                    lines.append("")

                return Response(message="\n".join(lines), break_loop=False)

            elif action == "add":
                if not video_id:
                    return Response(
                        message="Error: 'video_id' is required to add a comment.",
                        break_loop=False,
                    )
                if not text:
                    return Response(
                        message="Error: 'text' is required for the comment.",
                        break_loop=False,
                    )
                from usr.plugins.youtube.helpers.sanitize import extract_video_id, sanitize_text
                try:
                    video_id = extract_video_id(video_id)
                except ValueError as e:
                    return Response(message=f"Validation error: {type(e).__name__}", break_loop=False)

                text = sanitize_text(text, 10000)

                self.set_progress("Adding comment...")
                result = await client.add_comment(video_id, text)
                if result.get("error"):
                    return Response(
                        message=f"Error adding comment: {result.get('error')}",
                        break_loop=False,
                    )
                new_id = result.get("id", "unknown")
                return Response(
                    message=f"Comment added successfully.\nComment ID: {new_id}",
                    break_loop=False,
                )

            elif action == "reply":
                if not comment_id:
                    return Response(
                        message="Error: 'comment_id' is required to reply to a comment.",
                        break_loop=False,
                    )
                if not text:
                    return Response(
                        message="Error: 'text' is required for the reply.",
                        break_loop=False,
                    )
                from usr.plugins.youtube.helpers.sanitize import sanitize_text
                text = sanitize_text(text, 10000)

                self.set_progress("Replying to comment...")
                result = await client.reply_comment(comment_id, text)
                if result.get("error"):
                    return Response(
                        message=f"Error replying: {result.get('error')}",
                        break_loop=False,
                    )
                new_id = result.get("id", "unknown")
                return Response(
                    message=f"Reply added successfully.\nComment ID: {new_id}",
                    break_loop=False,
                )

            elif action in ("remove", "delete"):
                if not comment_id:
                    return Response(
                        message="Error: 'comment_id' is required to remove a comment.",
                        break_loop=False,
                    )
                self.set_progress("Removing comment...")
                result = await client.delete_comment(comment_id)
                if result.get("error"):
                    return Response(
                        message=f"Error removing comment: {result.get('error')}",
                        break_loop=False,
                    )
                return Response(
                    message=f"Comment {comment_id} removed successfully.",
                    break_loop=False,
                )

            else:
                return Response(
                    message=f"Error: Unknown action '{action}'. Use: list, add, reply, remove.",
                    break_loop=False,
                )
        except ValueError as e:
            return Response(message=f"Validation error: {type(e).__name__}", break_loop=False)
        except Exception as e:
            return Response(
                message=f"Comment operation failed: {type(e).__name__}",
                break_loop=False,
            )
        finally:
            await client.close()
