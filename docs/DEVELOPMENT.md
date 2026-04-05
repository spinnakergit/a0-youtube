# YouTube Integration Plugin — Development Guide

## Project Structure

```
a0-youtube/
├── plugin.yaml           # Plugin manifest
├── default_config.yaml   # Default settings
├── initialize.py         # Dependency installer
├── install.sh            # Deployment script
├── .gitignore            # Git exclusions
├── helpers/              # Shared modules
│   ├── __init__.py
│   ├── youtube_auth.py   # OAuth2 authentication
│   ├── youtube_client.py # YouTube API client
│   └── sanitize.py       # Validation & formatting
├── tools/                # Tool implementations (8 tools)
│   ├── youtube_upload.py
│   ├── youtube_search.py
│   ├── youtube_read.py
│   ├── youtube_comment.py
│   ├── youtube_playlist.py
│   ├── youtube_manage.py
│   ├── youtube_analytics.py
│   └── youtube_transcript.py
├── prompts/              # Tool prompt definitions (9 files)
│   ├── agent.system.tool_group.md
│   └── agent.system.tool.youtube_*.md
├── api/                  # API handlers
│   ├── youtube_config_api.py
│   └── youtube_test.py
├── webui/                # Dashboard and settings UI
│   ├── main.html
│   └── config.html
├── skills/               # Skill definitions (4 skills)
│   ├── youtube-upload/
│   ├── youtube-research/
│   ├── youtube-engage/
│   └── youtube-manage/
├── tests/                # Test suite
│   ├── regression_test.sh
│   └── HUMAN_TEST_PLAN.md
└── docs/                 # Documentation
    ├── README.md
    ├── QUICKSTART.md
    ├── SETUP.md
    └── DEVELOPMENT.md
```

## Development Setup

1. Start the dev container:
   ```bash
   docker start agent-zero-dev
   ```

2. Install the plugin:
   ```bash
   docker cp a0-youtube/. agent-zero-dev:/a0/usr/plugins/youtube/
   docker exec agent-zero-dev supervisorctl restart run_ui
   ```

3. Run tests:
   ```bash
   ./tests/regression_test.sh agent-zero-dev 50083
   ```

## Adding a New Tool

1. Create `tools/youtube_<action>.py` with a Tool subclass
2. Create `prompts/agent.system.tool.youtube_<action>.md`
3. Add the tool to relevant skills' `allowed_tools`
4. Add tests in `tests/regression_test.sh`
5. Update documentation

## Code Patterns

### Tool Template
```python
from helpers.tool import Tool, Response

class YoutubeFoo(Tool):
    async def execute(self, **kwargs) -> Response:
        action = self.args.get("action", "default")

        from usr.plugins.youtube.helpers.youtube_auth import get_youtube_config
        config = get_youtube_config(self.agent)

        from usr.plugins.youtube.helpers.youtube_client import YouTubeClient
        client = YouTubeClient(config)

        try:
            self.set_progress("Working...")
            # ... API calls ...
            return Response(message="Result", break_loop=False)
        except Exception as e:
            return Response(message=f"Error: {type(e).__name__}", break_loop=False)
        finally:
            await client.close()
```

### Async Wrapper Pattern
The YouTube API client uses `google-api-python-client` which is synchronous. All API calls are wrapped with `asyncio.run_in_executor` for async compatibility:
```python
async def _run(self, func, *args, **kwargs):
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, partial(func, *args, **kwargs))
```

## Code Style

- Follow existing patterns from Google/Bluesky plugins
- Use `async/await` for all I/O operations
- Always close client connections in try/finally
- Return `Response(message=..., break_loop=False)` from tools
- Use `logging.getLogger()` not `print()`
- All API handlers: `requires_csrf() -> True`
- WebUI: use `data-ytm=` attributes (main.html) / `data-yt=` (config.html) and `globalThis.fetchApi || fetch`
