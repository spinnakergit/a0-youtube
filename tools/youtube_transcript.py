from helpers.tool import Tool, Response


class YoutubeTranscript(Tool):
    """Get video transcripts/captions from YouTube."""

    async def execute(self, **kwargs) -> Response:
        video_id = self.args.get("video_id", "")
        language = self.args.get("language", "en")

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

        self.set_progress(f"Fetching transcript for {video_id}...")

        # Try youtube-transcript-api first (community library, no auth needed)
        try:
            transcript = await self._get_transcript_api(video_id, language)
            if transcript:
                return Response(message=transcript, break_loop=False)
        except Exception:
            pass

        # Fallback to YouTube Data API captions
        try:
            transcript = await self._get_captions_api(video_id, language)
            if transcript:
                return Response(message=transcript, break_loop=False)
        except Exception as e:
            return Response(
                message=(
                    f"Could not retrieve transcript for video {video_id}.\n"
                    f"Error: {type(e).__name__}\n"
                    "The video may not have captions available."
                ),
                break_loop=False,
            )

        return Response(
            message=f"No transcript available for video {video_id} in language '{language}'.",
            break_loop=False,
        )

    async def _get_transcript_api(self, video_id: str, language: str) -> str:
        """Try to get transcript using youtube-transcript-api library."""
        import asyncio

        def _fetch():
            from youtube_transcript_api import YouTubeTranscriptApi
            try:
                transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
                try:
                    transcript = transcript_list.find_transcript([language])
                except Exception:
                    transcript = transcript_list.find_generated_transcript([language])
                entries = transcript.fetch()
                lines = []
                for entry in entries:
                    timestamp = self._format_timestamp(entry.get("start", 0))
                    text = entry.get("text", "")
                    lines.append(f"[{timestamp}] {text}")
                return "\n".join(lines)
            except Exception:
                return None

        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, _fetch)

    async def _get_captions_api(self, video_id: str, language: str) -> str:
        """Fallback: use YouTube Data API to list captions."""
        import asyncio

        def _fetch():
            from usr.plugins.youtube.helpers.youtube_auth import get_youtube_config, build_service
            config = get_youtube_config(self.agent)
            svc = build_service(config)
            captions = svc.captions().list(
                part="snippet", videoId=video_id,
            ).execute()
            items = captions.get("items", [])
            if not items:
                return None

            # Find matching language
            caption_id = None
            for item in items:
                lang = item.get("snippet", {}).get("language", "")
                if lang == language:
                    caption_id = item["id"]
                    break
            if not caption_id and items:
                caption_id = items[0]["id"]
                language_found = items[0].get("snippet", {}).get("language", "unknown")
            else:
                language_found = language

            if not caption_id:
                return None

            # Note: downloading captions requires the video owner or OAuth
            available = []
            for item in items:
                snippet = item.get("snippet", {})
                lang = snippet.get("language", "?")
                name = snippet.get("name", "")
                kind = snippet.get("trackKind", "")
                available.append(f"  - {lang} ({kind}){': ' + name if name else ''}")

            return (
                f"Captions available for video {video_id}:\n"
                + "\n".join(available)
                + "\n\nNote: Direct caption download requires the youtube-transcript-api library. "
                "Install it with: pip install youtube-transcript-api"
            )

        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, _fetch)

    @staticmethod
    def _format_timestamp(seconds) -> str:
        """Convert seconds to HH:MM:SS format."""
        try:
            seconds = float(seconds)
        except (TypeError, ValueError):
            return "00:00"
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        return f"{minutes:02d}:{secs:02d}"
