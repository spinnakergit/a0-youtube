"""YouTube Data API v3 OAuth2 authentication module.

Supports:
- Google OAuth2 with credentials.json + token.json (same pattern as a0-google)
- API key for public read-only operations (search, video info)
- Session management with auto-refresh

Authentication flow:
1. User creates OAuth2 credentials at Google Cloud Console > APIs & Services > Credentials
2. User uploads credentials.json via plugin settings
3. Plugin generates an auth URL; user visits it and pastes the authorization code
4. Plugin exchanges the code for tokens and saves token.json
5. Tokens auto-refresh when expired
"""

import json
import logging
import os
import time
from pathlib import Path

logger = logging.getLogger("youtube_auth")

YOUTUBE_SCOPES = [
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/youtube.readonly",
]


class YouTubeAuthError(Exception):
    """Raised when OAuth2 authentication fails."""
    pass


class YouTubeAPIError(Exception):
    """Raised when a YouTube API call fails."""
    def __init__(self, error: str, status: int = 0):
        self.status = status
        super().__init__(error)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

def get_youtube_config(agent=None) -> dict:
    """Load plugin configuration through the A0 framework."""
    try:
        from helpers import plugins
        config = plugins.get_plugin_config("youtube", agent=agent) or {}
    except Exception:
        config_path = Path(__file__).parent.parent / "config.json"
        if config_path.exists():
            with open(config_path) as f:
                return json.load(f)
        config = {}
    return config


# ---------------------------------------------------------------------------
# File paths
# ---------------------------------------------------------------------------

def _data_dir(config: dict) -> Path:
    """Resolve the data directory for credential storage."""
    candidates = [
        Path(__file__).parent.parent / "data",
        Path("/a0/usr/plugins/youtube/data"),
        Path("/a0/plugins/youtube/data"),
        Path("/git/agent-zero/usr/plugins/youtube/data"),
    ]
    for p in candidates:
        if p.exists():
            return p
    candidates[0].mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(str(candidates[0]), 0o700)
    except OSError:
        pass
    return candidates[0]


def _credentials_path(config: dict) -> Path:
    """Locate credentials.json."""
    explicit = config.get("auth", {}).get("credentials_path", "")
    if explicit and Path(explicit).exists():
        return Path(explicit)
    data = _data_dir(config)
    return data / "credentials.json"


def _token_path(config: dict) -> Path:
    """Locate token.json."""
    return _data_dir(config) / "token.json"


def _pkce_path(config: dict) -> Path:
    """Temp file to persist PKCE code_verifier between auth URL and token exchange."""
    return _data_dir(config) / ".pkce_verifier"


def _usage_path(config: dict) -> Path:
    """Path to the usage tracking file."""
    return _data_dir(config) / "usage.json"


# ---------------------------------------------------------------------------
# Secure File I/O
# ---------------------------------------------------------------------------

def secure_write_json(path, data, indent: int = 2):
    """Write JSON to a file with restrictive permissions (0o600) and atomic rename."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(".tmp")
    try:
        fd = os.open(str(tmp_path), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump(data, f, indent=indent)
        os.replace(str(tmp_path), str(path))
    except Exception:
        try:
            tmp_path.unlink(missing_ok=True)
        except Exception:
            pass
        with open(path, "w") as f:
            json.dump(data, f, indent=indent)
        try:
            os.chmod(str(path), 0o600)
        except OSError:
            pass


def _read_json(path: Path) -> dict:
    """Read a JSON file, return empty dict if missing."""
    try:
        with open(path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


# ---------------------------------------------------------------------------
# API Key (for public read operations)
# ---------------------------------------------------------------------------

def get_api_key(config: dict) -> str:
    """Get the YouTube API key for public read operations."""
    return (config.get("api_key", "") or os.environ.get("YOUTUBE_API_KEY", "")).strip()


def has_api_key(config: dict) -> bool:
    """Check if an API key is configured."""
    return bool(get_api_key(config))


# ---------------------------------------------------------------------------
# OAuth2 Authentication
# ---------------------------------------------------------------------------

def get_credentials(config: dict):
    """Load or refresh OAuth2 credentials.

    Returns a google.oauth2.credentials.Credentials object or raises YouTubeAuthError.
    """
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request

    token_file = _token_path(config)
    creds = None

    if token_file.exists():
        try:
            creds = Credentials.from_authorized_user_file(str(token_file), YOUTUBE_SCOPES)
        except Exception:
            creds = None

    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
            _save_token(creds, config)
        except Exception as e:
            raise YouTubeAuthError(
                f"Token refresh failed: {type(e).__name__}. Re-authorize via plugin settings."
            )

    if not creds or not creds.valid:
        raise YouTubeAuthError(
            "Not authenticated. Complete OAuth flow via plugin settings."
        )

    return creds


def _save_token(creds, config: dict):
    """Persist token.json with restrictive permissions."""
    token_file = _token_path(config)
    token_file.parent.mkdir(parents=True, exist_ok=True)
    tmp = token_file.with_suffix(".tmp")
    try:
        fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(creds.to_json())
        os.replace(str(tmp), str(token_file))
    except Exception:
        try:
            tmp.unlink(missing_ok=True)
        except Exception:
            pass
        with open(str(token_file), "w") as f:
            f.write(creds.to_json())
        try:
            os.chmod(str(token_file), 0o600)
        except OSError:
            pass


def generate_auth_url(config: dict) -> str:
    """Generate the OAuth2 authorization URL for the user to visit."""
    from google_auth_oauthlib.flow import Flow

    creds_file = _credentials_path(config)
    if not creds_file.exists():
        raise YouTubeAuthError(
            "credentials.json not found. Upload it via plugin settings or "
            f"place it in {creds_file.parent}/"
        )

    flow = Flow.from_client_secrets_file(
        str(creds_file),
        scopes=YOUTUBE_SCOPES,
        redirect_uri="urn:ietf:wg:oauth:2.0:oob",
    )
    auth_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
    )

    code_verifier = getattr(flow, "code_verifier", None)
    if code_verifier:
        pkce_file = _pkce_path(config)
        try:
            fd = os.open(str(pkce_file), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w") as f:
                f.write(code_verifier)
        except Exception:
            pkce_file.write_text(code_verifier)

    return auth_url


def exchange_auth_code(config: dict, code: str):
    """Exchange an authorization code for credentials and save the token."""
    from google_auth_oauthlib.flow import Flow

    creds_file = _credentials_path(config)
    if not creds_file.exists():
        raise YouTubeAuthError("credentials.json not found.")

    flow = Flow.from_client_secrets_file(
        str(creds_file),
        scopes=YOUTUBE_SCOPES,
        redirect_uri="urn:ietf:wg:oauth:2.0:oob",
    )

    pkce_file = _pkce_path(config)
    if pkce_file.exists():
        try:
            flow.code_verifier = pkce_file.read_text().strip()
        except Exception:
            pass
        finally:
            try:
                pkce_file.unlink(missing_ok=True)
            except Exception:
                pass

    # Google returns ALL previously granted scopes (Gmail, Calendar, etc.)
    # when include_granted_scopes=true. Disable strict scope checking to
    # accept the broader scope set — we only need YouTube scopes to be present.
    os.environ["OAUTHLIB_RELAX_TOKEN_SCOPE"] = "1"
    try:
        flow.fetch_token(code=code)
    finally:
        os.environ.pop("OAUTHLIB_RELAX_TOKEN_SCOPE", None)
    creds = flow.credentials
    _save_token(creds, config)
    return creds


# ---------------------------------------------------------------------------
# Service builders
# ---------------------------------------------------------------------------

def build_service(config: dict, creds=None):
    """Build a YouTube Data API v3 service object."""
    from googleapiclient.discovery import build

    if creds is None:
        creds = get_credentials(config)

    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def build_service_with_key(config: dict):
    """Build a YouTube Data API v3 service using API key (public read only)."""
    from googleapiclient.discovery import build

    api_key = get_api_key(config)
    if not api_key:
        raise YouTubeAuthError("No API key configured.")

    return build("youtube", "v3", developerKey=api_key, cache_discovery=False)


# ---------------------------------------------------------------------------
# Authentication Status
# ---------------------------------------------------------------------------

def is_authenticated(config: dict) -> tuple:
    """Check if valid credentials exist by calling channels.list(mine=True).

    Returns (authenticated: bool, info_or_error: str).
    """
    try:
        creds = get_credentials(config)
        service = build_service(config, creds=creds)
        response = service.channels().list(part="snippet", mine=True).execute()
        items = response.get("items", [])
        if items:
            channel = items[0]
            title = channel.get("snippet", {}).get("title", "Unknown")
            channel_id = channel.get("id", "")
            return (True, f"{title} ({channel_id})")
        return (True, "Authenticated (no channel found)")
    except YouTubeAuthError as e:
        return (False, str(e))
    except Exception as e:
        return (False, f"Error: {type(e).__name__}")


# ---------------------------------------------------------------------------
# Usage Tracking
# ---------------------------------------------------------------------------

def get_usage(config: dict) -> dict:
    """Get current month's usage stats."""
    from datetime import datetime
    current_month = datetime.now().strftime("%Y-%m")
    usage = _read_json(_usage_path(config))
    if usage.get("month") != current_month:
        usage = {
            "month": current_month,
            "searches": 0,
            "uploads": 0,
            "comments": 0,
            "api_calls": 0,
        }
        secure_write_json(_usage_path(config), usage)
    return usage


def increment_usage(config: dict, field: str = "api_calls"):
    """Increment a usage counter for the current month."""
    usage = get_usage(config)
    usage[field] = usage.get(field, 0) + 1
    secure_write_json(_usage_path(config), usage)
