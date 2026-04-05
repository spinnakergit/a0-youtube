# Human Test Plan: YouTube Integration

> **Plugin:** `youtube`
> **Version:** 1.0.0
> **Type:** Content Management (Google OAuth2 + API key, 8 tools)
> **Prerequisite:** `regression_test.sh` passed 100%
> **Estimated Time:** 60-90 minutes

---

## How to Use This Plan

1. Work through each phase in order — phases are gated (Phase 2 requires Phase 1 pass, etc.)
2. For each test, perform the **Action**, check against **Expected**, tell Claude "Pass" or "Fail"
3. Claude will record results in `HUMAN_TEST_RESULTS.md` as you go
4. If any test fails: stop, troubleshoot with Claude, fix, then continue

**Start by telling Claude:** "Start human verification for youtube"

---

## Phase 0: Prerequisites & Environment

Before starting, confirm each item:

- [ ] **Container running:** `docker ps | grep <container-name>`
- [ ] **WebUI accessible:** Open `http://localhost:<port>` in browser
- [ ] **Plugin deployed:** `docker exec <container> ls /a0/usr/plugins/youtube/plugin.yaml`
- [ ] **Plugin enabled:** `docker exec <container> ls /a0/usr/plugins/youtube/.toggle-1`
- [ ] **Symlink exists:** `docker exec <container> ls -la /a0/plugins/youtube`
- [ ] **Google Cloud project:** YouTube Data API v3 enabled
- [ ] **OAuth credentials:** `credentials.json` ready for upload
- [ ] **API key:** YouTube Data API key available (for public search operations)
- [ ] **Test channel:** YouTube channel with at least one video
- [ ] **Test video file:** Small `.mp4` file in `/tmp/test.mp4` for upload testing
- [ ] **Test thumbnail:** Image file in `/tmp/thumb.jpg` for thumbnail testing
- [ ] **Regression passed:** `bash regression_test.sh <container> <port>` shows 100% pass

**Record your environment:**
```
Container:       _______________
Port:            _______________
Channel Name:    _______________
API Key:         _______________  (first 5 chars)
Test Video ID:   _______________
Test Video File: _______________
```

---

## Phase 1: WebUI Verification (8 tests)

Open the Agent Zero WebUI in your browser.

| ID | Test | Action | Expected | Result |
|----|------|--------|----------|--------|
| HV-01 | Plugin in list | Navigate to Settings > Plugins | "YouTube Integration" appears in the plugin list | |
| HV-02 | Toggle | Toggle the YouTube plugin off, then back on | Plugin disables/enables without error or page crash | |
| HV-03 | Dashboard loads | Click the YouTube plugin dashboard tab | `main.html` renders with status badge showing connection state | |
| HV-04 | Config loads | Click the YouTube plugin settings tab | `config.html` renders with Auth and Settings sections | |
| HV-05 | No console errors | Open browser DevTools (F12) > Console tab, reload the config page | Zero JavaScript errors in console | |
| HV-06 | Tab switching | Click between Auth / Settings tabs in config panel | Tabs switch cleanly, content updates without errors | |
| HV-07 | Data attributes | Inspect dashboard HTML elements | All dynamic elements use `data-yt=` attributes (no bare IDs) | |
| HV-08 | Dashboard info | View dashboard when connected | Channel info displays (name, subscriber count) with status badge | |

---

## Phase 2: Configuration & Connection (8 tests)

| ID | Test | Action | Expected | Result |
|----|------|--------|----------|--------|
| HV-09 | Upload credentials | Paste credentials.json content and click "Upload Credentials" in config Auth tab | Success message appears | |
| HV-10 | Get auth URL | Click "Get Authorization URL" | OAuth URL appears, copyable | |
| HV-11 | Complete OAuth | Copy URL, open in browser, authorize, get code, paste code, click "Submit Code" | Shows "Authenticated: [channel name]" | |
| HV-12 | Dashboard connected | Return to dashboard after OAuth | Status shows "Connected" with channel name | |
| HV-13 | API key config | Enter API key in settings, click Save | Success message appears | |
| HV-14 | API key masking | Reload the config page (F5) | API key shows masked (e.g., `xxxx****xxxx`), not plaintext | |
| HV-15 | Test connection | Click "Test Connection" on dashboard | Returns channel name and authentication status | |
| HV-16 | Restart persistence | Run `docker exec <container> supervisorctl restart run_ui`, wait 10s, reload WebUI | Plugin still configured, Test Connection still works (token.json preserved) | |

---

## Phase 3: Core Tools — youtube_search (4 tests)

Test via the Agent Zero chat interface. Type each prompt into the agent chat.

| ID | Test | Agent Prompt | Expected | Result |
|----|------|-------------|----------|--------|
| HV-17 | Search videos | "Search YouTube for python tutorial" | Returns list of videos with titles, channels, URLs | |
| HV-18 | Search channels | "Search YouTube channels about cooking" | Returns channel results (not videos) | |
| HV-19 | Search with limit | "Search YouTube for 'machine learning' and show me 3 results" | Returns exactly 3 results | |
| HV-20 | Empty search | "Search YouTube for 'asdkjhqwkejhasdkjhqwe'" | Returns empty results or "no results found" gracefully | |

---

## Phase 4: Core Tools — youtube_read (5 tests)

| ID | Test | Agent Prompt | Expected | Result |
|----|------|-------------|----------|--------|
| HV-21 | Video details | "Get details for YouTube video `<VIDEO_ID>`" | Returns title, channel, stats (views, likes, comments) | |
| HV-22 | URL parsing | "Get info from https://www.youtube.com/watch?v=`<VIDEO_ID>`" | URL parsed correctly, returns same details as HV-21 | |
| HV-23 | My channel info | "Show me my YouTube channel" | Returns channel name, subscriber count, video count | |
| HV-24 | Video statistics | "Get stats for video `<VIDEO_ID>`" | Returns views, likes, comments, duration | |
| HV-25 | List subscriptions | "List my YouTube subscriptions" | Returns list of subscribed channels | |

---

## Phase 5: Core Tools — youtube_transcript (3 tests)

| ID | Test | Agent Prompt | Expected | Result |
|----|------|-------------|----------|--------|
| HV-26 | Get transcript | "Get the transcript for video `<VIDEO_ID>`" | Returns timestamped transcript text | |
| HV-27 | No captions video | "Get the transcript for video `<VIDEO_ID_NO_CAPTIONS>`" | Returns graceful error message about missing captions | |
| HV-28 | Transcript language | "Get the English transcript for video `<VIDEO_ID>`" | Returns transcript in requested language (if available) | |

---

## Phase 6: Core Tools — youtube_upload (4 tests)

| ID | Test | Agent Prompt | Expected | Result |
|----|------|-------------|----------|--------|
| HV-29 | Upload video | "Upload /tmp/test.mp4 to YouTube with title 'Test Upload' as private" | Video uploads successfully, returns video ID and URL | |
| HV-30 | Verify upload | Check YouTube Studio for the uploaded video | Video exists as private with title "Test Upload" | |
| HV-31 | Missing file | "Upload /nonexistent/video.mp4 to YouTube" | Returns clear "File not found" error, no crash | |
| HV-32 | Missing args | Ask agent to upload without specifying a file path | Returns clear "file_path is required" error | |

---

## Phase 7: Core Tools — youtube_manage (4 tests)

| ID | Test | Agent Prompt | Expected | Result |
|----|------|-------------|----------|--------|
| HV-33 | Update title | "Update video `<VIDEO_ID>` title to 'Updated Test Title'" | Title changes on YouTube | |
| HV-34 | Update privacy | "Make video `<VIDEO_ID>` unlisted" | Privacy status updates correctly | |
| HV-35 | Set thumbnail | "Set thumbnail for video `<VIDEO_ID>` from /tmp/thumb.jpg" | Thumbnail updates (may require verified account) | |
| HV-36 | Remove video | "Remove YouTube video `<TEST_VIDEO_ID>`" | Video is removed (verify on YouTube) | |

---

## Phase 8: Core Tools — youtube_comment (4 tests)

| ID | Test | Agent Prompt | Expected | Result |
|----|------|-------------|----------|--------|
| HV-37 | List comments | "List comments on video `<VIDEO_ID>`" | Returns comments with authors and text | |
| HV-38 | Add comment | "Comment on video `<VIDEO_ID>`: Great content!" | Comment appears on the video | |
| HV-39 | Reply to comment | "Reply to comment `<COMMENT_ID>`: Thanks!" | Reply appears threaded under the comment | |
| HV-40 | Remove comment | "Remove comment `<COMMENT_ID>`" | Comment is removed | |

---

## Phase 9: Core Tools — youtube_playlist (4 tests)

| ID | Test | Agent Prompt | Expected | Result |
|----|------|-------------|----------|--------|
| HV-41 | List playlists | "List my YouTube playlists" | Returns playlists with titles and video counts | |
| HV-42 | Create playlist | "Create a private playlist called 'Test Playlist'" | Playlist created, returns playlist ID | |
| HV-43 | Add to playlist | "Add video `<VIDEO_ID>` to playlist `<PLAYLIST_ID>`" | Video added to playlist | |
| HV-44 | Remove from playlist | "Remove item `<ITEM_ID>` from playlist" | Video removed from playlist | |

---

## Phase 10: Core Tools — youtube_analytics (2 tests)

| ID | Test | Agent Prompt | Expected | Result |
|----|------|-------------|----------|--------|
| HV-45 | Channel stats | "Get my YouTube channel stats" | Returns subscriber count, total views, video count | |
| HV-46 | Video analytics | "Show analytics for video `<VIDEO_ID>`" | Returns views, watch time, engagement metrics | |

---

## Phase 11: Error Handling (5 tests)

| ID | Test | Action | Expected | Result |
|----|------|--------|----------|--------|
| HV-47 | Invalid video ID | Ask agent: "Get details for video INVALID" | Returns clear validation error, no crash | |
| HV-48 | Non-existent video | Ask agent: "Get details for video xxxxxxxxxxx" | Returns "Video not found" (not a stack trace) | |
| HV-49 | Missing auth | Remove token.json and try a write operation (e.g., upload) | Returns clear "Not authenticated" error, suggests re-authorizing | |
| HV-50 | Bad API key | Enter invalid API key in config, try a search | Returns clear authentication error | |
| HV-51 | Quota exhaustion | (If testable) Exceed API quota | Returns clear quota error message, not a crash | |

---

## Phase 12: Security & Access Control (4 tests)

| ID | Test | Action | Expected | Result |
|----|------|--------|----------|--------|
| HV-52 | CSRF enforcement | Run: `curl -X POST http://localhost:<port>/api/plugins/youtube/youtube_test -H "Content-Type: application/json" -d '{}'` | 403 Forbidden (no CSRF token) | |
| HV-53 | Credentials masking | Check config API response for credentials fields | OAuth credentials and API key are masked, never returned in plaintext | |
| HV-54 | Token file permissions | Run: `docker exec <container> stat -c '%a' /a0/usr/plugins/youtube/data/token.json 2>/dev/null` | File permissions are 600 (owner read/write only) | |
| HV-55 | No credentials in logs | Run: `docker exec <container> grep -r "AIza\|ya29\|credentials" /a0/logs/ 2>/dev/null \| head -5` | No API keys or OAuth tokens appear in log files | |

**Note for HV-52:** You'll need a valid CSRF token for authenticated requests. Get one from:
```bash
curl -s http://localhost:<port>/api/csrf_token -c cookies.txt
# Then use the token from the response in subsequent requests
```

---

## Phase 13: Edge Cases (4 tests)

| ID | Test | Action | Expected | Result |
|----|------|--------|----------|--------|
| HV-56 | Unicode in title | Ask agent: "Update video `<VIDEO_ID>` title to 'Test Unicode title'" | Title updates with special characters preserved | |
| HV-57 | Long description | Ask agent to update video description with 5000+ characters | Description saved or truncated gracefully with message | |
| HV-58 | Rapid API calls | Ask agent to search, then immediately get details, then list playlists | All three operations complete without rate-limit crash | |
| HV-59 | Concurrent tool use | Ask agent a complex request like "Search for 'python' and also list my playlists" | Agent handles multi-tool request without conflict | |

---

## Phase 14: Documentation Spot-Check (3 tests)

| ID | Test | Action | Expected | Result |
|----|------|--------|----------|--------|
| HV-60 | README accuracy | Read README.md. Does it list 8 tools? | Tools listed match: youtube_upload, youtube_search, youtube_read, youtube_comment, youtube_playlist, youtube_manage, youtube_analytics, youtube_transcript | |
| HV-61 | QUICKSTART works | Follow QUICKSTART.md steps. Are they accurate? | Steps match actual process (GCP setup, OAuth, API key, install, test) | |
| HV-62 | Example prompt | Try an example prompt from the docs | It works as described | |

---

## Phase 15: Sign-Off

```
Plugin:           YouTube Integration
Version:          1.0.0
Container:        _______________
Port:             _______________
Date:             _______________
Tester:           _______________

Regression Tests: ___/___ PASS
Human Tests:      ___/62  PASS  ___/62 FAIL  ___/62 SKIP
Security Assessment: Pending / Complete (see SECURITY_ASSESSMENT_RESULTS.md)

Overall:          [ ] APPROVED  [ ] NEEDS WORK  [ ] BLOCKED

Notes:
_______________________________________________________________
_______________________________________________________________
_______________________________________________________________
```

---

## Quick Troubleshooting

| Problem | Check |
|---------|-------|
| "Test Connection" fails | Is OAuth completed? Is credentials.json valid? Check container network. |
| Agent doesn't use YouTube tools | Is plugin enabled (.toggle-1)? Restart run_ui after deploy. |
| OAuth URL not generated | Is credentials.json uploaded? Check GCP project has YouTube Data API v3 enabled. |
| Upload fails | Is OAuth token valid? File exists? Check quota: YouTube API has daily upload limits. |
| Transcript not found | Video may not have captions. Try a video known to have subtitles. |
| API key errors | Is key restricted to YouTube Data API v3? Check GCP console for key status. |
| 403 quota errors | YouTube API daily quota exceeded. Wait 24h or request quota increase in GCP. |
| Comments disabled | Some videos have comments disabled. Use a video you own for comment testing. |
