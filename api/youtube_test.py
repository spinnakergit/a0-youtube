"""API endpoint: Test YouTube connection (verify OAuth, get channel info).
URL: POST /api/plugins/youtube/youtube_test
"""
from helpers.api import ApiHandler, Request, Response


class YoutubeTest(ApiHandler):

    @classmethod
    def get_methods(cls) -> list[str]:
        return ["GET", "POST"]

    @classmethod
    def requires_csrf(cls) -> bool:
        return True

    async def process(self, input: dict, request: Request) -> dict | Response:
        try:
            from usr.plugins.youtube.helpers.youtube_auth import (
                get_youtube_config, is_authenticated, has_api_key,
            )

            config = get_youtube_config()
            authenticated, info = is_authenticated(config)

            if authenticated:
                return {
                    "ok": True,
                    "authenticated": True,
                    "channel": info,
                    "has_api_key": has_api_key(config),
                }
            else:
                # Check if at least API key works
                api_key_ok = False
                if has_api_key(config):
                    try:
                        from usr.plugins.youtube.helpers.youtube_auth import build_service_with_key
                        svc = build_service_with_key(config)
                        svc.search().list(
                            part="id", q="test", maxResults=1,
                        ).execute()
                        api_key_ok = True
                    except Exception:
                        pass

                return {
                    "ok": api_key_ok,
                    "authenticated": False,
                    "error": info,
                    "has_api_key": has_api_key(config),
                    "api_key_valid": api_key_ok,
                }

        except Exception as e:
            return {
                "ok": False,
                "authenticated": False,
                "error": f"Connection failed: {type(e).__name__}",
            }
