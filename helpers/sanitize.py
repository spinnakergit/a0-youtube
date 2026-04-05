"""Input validation and output formatting for YouTube plugin."""

import re
import logging

logger = logging.getLogger("youtube_sanitize")

# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
CHANNEL_ID_RE = re.compile(r"^UC[A-Za-z0-9_-]{22}$")
PLAYLIST_ID_RE = re.compile(r"^(PL|UU|FL|LL|WL)[A-Za-z0-9_-]+$")

# URL patterns for extracting video IDs
VIDEO_URL_PATTERNS = [
    re.compile(r"(?:youtube\.com/watch\?.*v=|youtu\.be/)([A-Za-z0-9_-]{11})"),
    re.compile(r"youtube\.com/embed/([A-Za-z0-9_-]{11})"),
    re.compile(r"youtube\.com/v/([A-Za-z0-9_-]{11})"),
    re.compile(r"youtube\.com/shorts/([A-Za-z0-9_-]{11})"),
]


def validate_video_id(video_id: str) -> str:
    """Validate an 11-character YouTube video ID.

    Raises ValueError if invalid.
    """
    video_id = video_id.strip()
    if not video_id:
        raise ValueError("Video ID cannot be empty.")
    if not VIDEO_ID_RE.match(video_id):
        raise ValueError(
            f"Invalid video ID '{video_id}': must be exactly 11 characters "
            "of letters, digits, hyphens, and underscores."
        )
    return video_id


def validate_channel_id(channel_id: str) -> str:
    """Validate a YouTube channel ID (UC... format).

    Raises ValueError if invalid.
    """
    channel_id = channel_id.strip()
    if not channel_id:
        raise ValueError("Channel ID cannot be empty.")
    if not CHANNEL_ID_RE.match(channel_id):
        raise ValueError(
            f"Invalid channel ID '{channel_id}': must start with 'UC' "
            "followed by 22 alphanumeric characters."
        )
    return channel_id


def validate_playlist_id(playlist_id: str) -> str:
    """Validate a YouTube playlist ID (PL... format).

    Raises ValueError if invalid.
    """
    playlist_id = playlist_id.strip()
    if not playlist_id:
        raise ValueError("Playlist ID cannot be empty.")
    if not PLAYLIST_ID_RE.match(playlist_id):
        raise ValueError(
            f"Invalid playlist ID '{playlist_id}': must start with 'PL', 'UU', "
            "'FL', 'LL', or 'WL' followed by alphanumeric characters."
        )
    return playlist_id


def extract_video_id(url_or_id: str) -> str:
    """Extract a video ID from a YouTube URL or return the ID directly.

    Supports:
    - https://www.youtube.com/watch?v=VIDEO_ID
    - https://youtu.be/VIDEO_ID
    - https://www.youtube.com/embed/VIDEO_ID
    - https://www.youtube.com/shorts/VIDEO_ID
    - Bare 11-character video IDs
    """
    url_or_id = url_or_id.strip()
    if not url_or_id:
        raise ValueError("URL or video ID cannot be empty.")

    # Try as bare video ID first
    if VIDEO_ID_RE.match(url_or_id):
        return url_or_id

    # Try URL patterns
    for pattern in VIDEO_URL_PATTERNS:
        match = pattern.search(url_or_id)
        if match:
            return match.group(1)

    raise ValueError(
        f"Could not extract video ID from '{url_or_id}'. "
        "Provide a YouTube URL or an 11-character video ID."
    )


def sanitize_text(text: str, max_length: int = 5000) -> str:
    """Sanitize text input: strip, truncate, remove null bytes."""
    if not text:
        return ""
    text = text.strip()
    text = text.replace("\x00", "")
    if len(text) > max_length:
        text = text[:max_length]
    return text


def sanitize_tags(tags) -> list:
    """Sanitize a list of tags for YouTube."""
    if not tags:
        return []
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",")]
    return [sanitize_text(t, 100) for t in tags if t and t.strip()][:500]


# ---------------------------------------------------------------------------
# Formatting
# ---------------------------------------------------------------------------

def _human_number(n) -> str:
    """Format a large number for display (e.g., 1.2M, 45K)."""
    try:
        n = int(n)
    except (TypeError, ValueError):
        return str(n)
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}K"
    return str(n)


def _human_duration(iso_duration: str) -> str:
    """Convert ISO 8601 duration (PT1H2M3S) to human-readable."""
    if not iso_duration:
        return "Unknown"
    match = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso_duration)
    if not match:
        return iso_duration
    hours = int(match.group(1) or 0)
    minutes = int(match.group(2) or 0)
    seconds = int(match.group(3) or 0)
    parts = []
    if hours:
        parts.append(f"{hours}h")
    if minutes:
        parts.append(f"{minutes}m")
    if seconds or not parts:
        parts.append(f"{seconds}s")
    return " ".join(parts)


def format_video(video: dict) -> str:
    """Format a single video for display."""
    snippet = video.get("snippet", {})
    stats = video.get("statistics", {})
    content = video.get("contentDetails", {})
    video_id = video.get("id", "")
    if isinstance(video_id, dict):
        video_id = video_id.get("videoId", "")

    title = snippet.get("title", "Untitled")
    channel = snippet.get("channelTitle", "Unknown")
    published = snippet.get("publishedAt", "")[:10]
    description = snippet.get("description", "")
    if len(description) > 200:
        description = description[:200] + "..."

    lines = [f"**{title}**"]
    lines.append(f"  Channel: {channel}")
    if published:
        lines.append(f"  Published: {published}")

    duration = _human_duration(content.get("duration", ""))
    if duration != "Unknown":
        lines.append(f"  Duration: {duration}")

    stat_parts = []
    if stats.get("viewCount"):
        stat_parts.append(f"{_human_number(stats['viewCount'])} views")
    if stats.get("likeCount"):
        stat_parts.append(f"{_human_number(stats['likeCount'])} likes")
    if stats.get("commentCount"):
        stat_parts.append(f"{_human_number(stats['commentCount'])} comments")
    if stat_parts:
        lines.append(f"  Stats: {' | '.join(stat_parts)}")

    if description:
        lines.append(f"  Description: {description}")

    lines.append(f"  URL: https://www.youtube.com/watch?v={video_id}")
    return "\n".join(lines)


def format_videos(videos: list) -> str:
    """Format a list of videos for display."""
    if not videos:
        return "No videos found."
    return "\n\n".join(format_video(v) for v in videos)


def format_channel(channel: dict) -> str:
    """Format channel information for display."""
    snippet = channel.get("snippet", {})
    stats = channel.get("statistics", {})

    title = snippet.get("title", "Unknown")
    description = snippet.get("description", "")
    if len(description) > 300:
        description = description[:300] + "..."
    custom_url = snippet.get("customUrl", "")
    channel_id = channel.get("id", "")

    lines = [f"**{title}**"]
    if custom_url:
        lines.append(f"  URL: https://www.youtube.com/{custom_url}")
    elif channel_id:
        lines.append(f"  URL: https://www.youtube.com/channel/{channel_id}")

    stat_parts = []
    if stats.get("subscriberCount"):
        stat_parts.append(f"{_human_number(stats['subscriberCount'])} subscribers")
    if stats.get("videoCount"):
        stat_parts.append(f"{_human_number(stats['videoCount'])} videos")
    if stats.get("viewCount"):
        stat_parts.append(f"{_human_number(stats['viewCount'])} total views")
    if stat_parts:
        lines.append(f"  Stats: {' | '.join(stat_parts)}")

    if description:
        lines.append(f"  Description: {description}")

    return "\n".join(lines)


def format_comment(comment: dict) -> str:
    """Format a comment for display."""
    snippet = comment.get("snippet", {})
    # Handle both top-level comment and reply formats
    if "topLevelComment" in snippet:
        inner = snippet["topLevelComment"].get("snippet", {})
        reply_count = snippet.get("totalReplyCount", 0)
    else:
        inner = snippet
        reply_count = 0

    author = inner.get("authorDisplayName", "Unknown")
    text = inner.get("textDisplay", "")
    published = inner.get("publishedAt", "")[:10]
    likes = inner.get("likeCount", 0)

    lines = [f"**{author}** ({published})"]
    lines.append(f"  {text}")

    meta_parts = []
    if likes:
        meta_parts.append(f"{likes} likes")
    if reply_count:
        meta_parts.append(f"{reply_count} replies")
    if meta_parts:
        lines.append(f"  [{' | '.join(meta_parts)}]")

    return "\n".join(lines)


def format_playlist(playlist: dict) -> str:
    """Format a playlist for display."""
    snippet = playlist.get("snippet", {})
    content = playlist.get("contentDetails", {})

    title = snippet.get("title", "Untitled")
    description = snippet.get("description", "")
    if len(description) > 200:
        description = description[:200] + "..."
    channel = snippet.get("channelTitle", "Unknown")
    item_count = content.get("itemCount", "?")
    playlist_id = playlist.get("id", "")

    lines = [f"**{title}** ({item_count} videos)"]
    lines.append(f"  Channel: {channel}")
    if description:
        lines.append(f"  Description: {description}")
    if playlist_id:
        lines.append(f"  URL: https://www.youtube.com/playlist?list={playlist_id}")

    return "\n".join(lines)
