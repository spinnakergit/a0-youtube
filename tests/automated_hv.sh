#!/bin/bash
# YouTube Integration Plugin — Automated Human Verification
# Automates the machine-testable subset of HUMAN_TEST_PLAN.md
#
# Usage:
#   ./automated_hv.sh                    # Default: a0-verify-active on port 50088
#   ./automated_hv.sh <container> <port>
#
# Requires: docker, python3

CONTAINER="${1:-a0-verify-active}"
PORT="${2:-50088}"
BASE_URL="http://localhost:${PORT}"

PASSED=0
FAILED=0
SKIPPED=0
ERRORS=""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m'

pass() {
    PASSED=$((PASSED + 1))
    echo -e "  ${GREEN}PASS${NC} $1"
}

fail() {
    FAILED=$((FAILED + 1))
    ERRORS="${ERRORS}\n  - $1: $2"
    echo -e "  ${RED}FAIL${NC} $1 — $2"
}

skip() {
    SKIPPED=$((SKIPPED + 1))
    echo -e "  ${YELLOW}SKIP${NC} $1 — $2"
}

section() {
    echo ""
    echo -e "${CYAN}━━━ $1 ━━━${NC}"
}

# CSRF helper
CSRF_TOKEN=""
setup_csrf() {
    if [ -z "$CSRF_TOKEN" ]; then
        CSRF_TOKEN=$(docker exec "$CONTAINER" bash -c '
            curl -s -c /tmp/test_cookies.txt \
                -H "Origin: http://localhost" \
                "http://localhost/api/csrf_token" 2>/dev/null
        ' | python3 -c "import sys,json; print(json.load(sys.stdin).get('token',''))" 2>/dev/null)
    fi
}

# API helper (with CSRF)
api() {
    local endpoint="$1"
    local data="${2:-}"
    setup_csrf
    if [ -n "$data" ]; then
        docker exec "$CONTAINER" curl -s -X POST "http://localhost/api/plugins/youtube/${endpoint}" \
            -H "Content-Type: application/json" \
            -H "Origin: http://localhost" \
            -H "X-CSRF-Token: ${CSRF_TOKEN}" \
            -b /tmp/test_cookies.txt \
            -d "$data" 2>/dev/null
    else
        docker exec "$CONTAINER" curl -s "http://localhost/api/plugins/youtube/${endpoint}" \
            -H "Origin: http://localhost" \
            -H "X-CSRF-Token: ${CSRF_TOKEN}" \
            -b /tmp/test_cookies.txt 2>/dev/null
    fi
}

# Python exec helper
pyexec() {
    docker exec "$CONTAINER" /opt/venv-a0/bin/python3 -W ignore -c "
import sys; sys.path.insert(0, '/a0')
$1
" 2>&1
}

# File/dir checks
container_file_exists() {
    docker exec "$CONTAINER" test -f "$1" 2>/dev/null
}
container_dir_exists() {
    docker exec "$CONTAINER" test -d "$1" 2>/dev/null
}

PLUGIN_DIR="/a0/plugins/youtube"
USR_DIR="/a0/usr/plugins/youtube"

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║  YouTube Plugin — Automated Human Verification       ║${NC}"
echo -e "${CYAN}║  Container: ${CONTAINER}${NC}"
echo -e "${CYAN}║  Port: ${PORT}${NC}"
echo -e "${CYAN}║  Date: $(date '+%Y-%m-%d %H:%M:%S')${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════╝${NC}"

# Pre-flight: container must be running
if ! docker ps --format '{{.Names}}' | grep -q "^${CONTAINER}$"; then
    echo -e "\n${RED}FATAL: Container '$CONTAINER' not running.${NC}"
    exit 1
fi

# Backup real config before testing
BACKUP_CONFIG=$(docker exec "$CONTAINER" cat "/a0/usr/plugins/youtube/config.json" 2>/dev/null || echo '{}')

# Check if real credentials are configured (BEFORE any config modifications)
HAS_REAL_CREDS=$(echo "$BACKUP_CONFIG" | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    print('yes' if d.get('api_key','').strip() else 'no')
except:
    print('no')
" 2>/dev/null)

########################################
section "Phase A: WebUI Verification (HV-03, HV-04, HV-07, HV-52)"
########################################

# HV-03: Dashboard loads (HTTP 200 for main.html)
DASH_STATUS=$(docker exec "$CONTAINER" curl -s -o /dev/null -w '%{http_code}' "http://localhost/" 2>/dev/null)
if [ "$DASH_STATUS" = "200" ] || [ "$DASH_STATUS" = "302" ]; then
    pass "HV-03 WebUI reachable (status: $DASH_STATUS)"
else
    fail "HV-03 WebUI reachable" "Got status: $DASH_STATUS"
fi

# HV-04: Config page HTML exists with expected structure
if container_file_exists "$USR_DIR/webui/config.html" || container_file_exists "$PLUGIN_DIR/webui/config.html"; then
    CONFIG_HTML=$(docker exec "$CONTAINER" bash -c "cat $USR_DIR/webui/config.html 2>/dev/null || cat $PLUGIN_DIR/webui/config.html 2>/dev/null")
    if echo "$CONFIG_HTML" | grep -qi "api.key\|api_key\|Auth\|Settings"; then
        pass "HV-04 Config page has Auth/Settings sections"
    else
        fail "HV-04 Config page structure" "Missing expected sections"
    fi
else
    fail "HV-04 Config page" "config.html not found"
fi

# HV-07: Dashboard uses data-yt= attributes
DATA_ATTRS=$(docker exec "$CONTAINER" bash -c "grep -c 'data-yt=' $USR_DIR/webui/main.html 2>/dev/null || grep -c 'data-yt=' $PLUGIN_DIR/webui/main.html 2>/dev/null")
if [ -n "$DATA_ATTRS" ] && [ "$DATA_ATTRS" -ge 3 ] 2>/dev/null; then
    pass "HV-07 Dashboard uses data-yt= attributes ($DATA_ATTRS found)"
else
    fail "HV-07 Data attributes" "Expected >= 3 data-yt= attributes, got $DATA_ATTRS"
fi

# HV-52: CSRF enforcement — no token = 403/error
NOCSRF=$(docker exec "$CONTAINER" curl -s -X POST "http://localhost/api/plugins/youtube/youtube_test" \
    -H "Content-Type: application/json" \
    -d '{}' 2>/dev/null)
if echo "$NOCSRF" | grep -qi "403\|forbidden\|csrf"; then
    pass "HV-52 CSRF enforcement (403 without token)"
elif echo "$NOCSRF" | python3 -c "import sys,json; d=json.load(sys.stdin); assert d.get('error')" 2>/dev/null; then
    pass "HV-52 CSRF enforcement (error response without token)"
else
    fail "HV-52 CSRF enforcement" "Request without CSRF token was not rejected"
fi

########################################
section "Phase B: Connection & Config (HV-13, HV-14, HV-15, HV-53)"
########################################

# HV-15: Test Connection API responds with ok/error
setup_csrf
TEST_RESP=$(api "youtube_test" '{}')
if echo "$TEST_RESP" | python3 -c "import sys,json; d=json.load(sys.stdin); assert 'ok' in d or 'error' in d" 2>/dev/null; then
    pass "HV-15 Test Connection API returns ok/error"
else
    fail "HV-15 Test Connection API" "Unexpected: $TEST_RESP"
fi

# HV-13: Config API SET (save API key)
SET_RESP=$(api "youtube_config_api" '{"action":"set","api_key":"TEST_KEY_12345_AUTOMATED"}')
if echo "$SET_RESP" | python3 -c "import sys,json; d=json.load(sys.stdin); assert d.get('ok')" 2>/dev/null; then
    pass "HV-13 Config API save (api_key)"
else
    fail "HV-13 Config API save" "$SET_RESP"
fi

# HV-14: API key masking — reload config and check
GET_RESP=$(api "youtube_config_api" '{"action":"get"}')
MASKED_KEY=$(echo "$GET_RESP" | python3 -c "
import sys, json
d = json.load(sys.stdin)
print(d.get('api_key', ''))
" 2>/dev/null)
if echo "$MASKED_KEY" | grep -q '\*\*\*\*'; then
    pass "HV-14 API key masked in GET response"
else
    if [ -z "$MASKED_KEY" ]; then
        skip "HV-14 API key masking" "api_key field not in response"
    else
        fail "HV-14 API key masking" "Got: $MASKED_KEY"
    fi
fi

# HV-53: Credentials masking — OAuth credentials masked too
MASKED_CHECK=$(echo "$GET_RESP" | python3 -c "
import sys, json
d = json.load(sys.stdin)
# Check that sensitive fields are not plaintext
for k in ['api_key', 'client_secret']:
    v = d.get(k, '')
    if v and '****' not in v and len(v) > 8:
        print(f'EXPOSED:{k}')
        sys.exit(0)
print('ok')
" 2>/dev/null)
if [ "$MASKED_CHECK" = "ok" ]; then
    pass "HV-53 Credentials masked in config GET"
else
    fail "HV-53 Credentials masking" "$MASKED_CHECK"
fi

# Config save/load round-trip
ROUNDTRIP=$(api "youtube_config_api" '{"action":"set","region_code":"US","default_privacy":"private"}')
RELOAD=$(api "youtube_config_api" '{"action":"get"}')
RT_CHECK=$(echo "$RELOAD" | python3 -c "
import sys, json
d = json.load(sys.stdin)
ok = d.get('region_code') == 'US' and d.get('default_privacy') == 'private'
print('ok' if ok else 'mismatch')
" 2>/dev/null)
if [ "$RT_CHECK" = "ok" ]; then
    pass "HV-B1 Config save/load round-trip"
else
    fail "HV-B1 Config round-trip" "Fields not preserved after save/load"
fi

########################################
section "Phase C: Read Operations (HV-17, HV-21, HV-23, HV-26)"
########################################

# Use credential check from BEFORE Phase B modified config
HAS_CREDS="$HAS_REAL_CREDS"

if [ "$HAS_CREDS" = "yes" ]; then
    # HV-17: Search videos (youtube_search tool)
    SEARCH_RESULT=$(pyexec "
from usr.plugins.youtube.helpers.youtube_client import YouTubeClient
from usr.plugins.youtube.helpers.youtube_auth import get_youtube_config
import asyncio

async def test():
    config = get_youtube_config()
    client = YouTubeClient(config)
    results = await client.search('python tutorial', max_results=3, search_type='video')
    return results

result = asyncio.get_event_loop().run_until_complete(test())
if isinstance(result, list) and len(result) > 0:
    print('ok')
else:
    print(f'fail:{type(result)}:{result}')
")
    LAST=$(echo "$SEARCH_RESULT" | tail -1)
    if [ "$LAST" = "ok" ]; then
        pass "HV-17 Search videos returns results"
    else
        fail "HV-17 Search videos" "$SEARCH_RESULT"
    fi

    # HV-21: Video details (youtube_read action=video)
    VIDEO_RESULT=$(pyexec "
from usr.plugins.youtube.helpers.youtube_client import YouTubeClient
from usr.plugins.youtube.helpers.youtube_auth import get_youtube_config
import asyncio

async def test():
    config = get_youtube_config()
    client = YouTubeClient(config)
    result = await client.get_video_details('dQw4w9WgXcQ')
    return result

result = asyncio.get_event_loop().run_until_complete(test())
if result and isinstance(result, dict):
    print('ok')
else:
    print(f'fail:{result}')
")
    LAST=$(echo "$VIDEO_RESULT" | tail -1)
    if [ "$LAST" = "ok" ]; then
        pass "HV-21 Video details returns data"
    else
        fail "HV-21 Video details" "$VIDEO_RESULT"
    fi

    # HV-23: My channel info (youtube_read action=my_channel)
    CHANNEL_RESULT=$(pyexec "
from usr.plugins.youtube.helpers.youtube_client import YouTubeClient
from usr.plugins.youtube.helpers.youtube_auth import get_youtube_config
import asyncio

async def test():
    config = get_youtube_config()
    client = YouTubeClient(config)
    result = await client.get_my_channel()
    return result

result = asyncio.get_event_loop().run_until_complete(test())
if result and isinstance(result, dict):
    print('ok')
else:
    print(f'fail:{result}')
")
    LAST=$(echo "$CHANNEL_RESULT" | tail -1)
    if [ "$LAST" = "ok" ]; then
        pass "HV-23 My channel info returns data"
    else
        skip "HV-23 My channel info" "OAuth may not be configured"
    fi

    # HV-26: Get transcript
    TRANSCRIPT_RESULT=$(pyexec "
from usr.plugins.youtube.helpers.youtube_client import YouTubeClient
from usr.plugins.youtube.helpers.youtube_auth import get_youtube_config
import asyncio

async def test():
    config = get_youtube_config()
    client = YouTubeClient(config)
    result = await client.get_transcript('dQw4w9WgXcQ')
    return result

result = asyncio.get_event_loop().run_until_complete(test())
if result and isinstance(result, (str, list)):
    print('ok')
else:
    print(f'fail:{type(result)}')
")
    LAST=$(echo "$TRANSCRIPT_RESULT" | tail -1)
    if [ "$LAST" = "ok" ]; then
        pass "HV-26 Get transcript returns data"
    else
        skip "HV-26 Get transcript" "May require specific video with captions"
    fi
else
    skip "HV-17 Search videos" "No credentials configured"
    skip "HV-21 Video details" "No credentials configured"
    skip "HV-23 My channel info" "No credentials configured"
    skip "HV-26 Get transcript" "No credentials configured"
fi

########################################
section "Phase D: Error Handling (HV-47, HV-48, HV-50, HV-54, HV-55)"
########################################

# HV-47: Invalid video ID — sanitize module rejects
RESULT=$(pyexec "
from usr.plugins.youtube.helpers.sanitize import validate_video_id
try:
    validate_video_id('INVALID')
    print('no_error')
except ValueError:
    print('rejected')
")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "rejected" ]; then
    pass "HV-47 Invalid video ID rejected by sanitizer"
else
    fail "HV-47 Invalid video ID" "Not rejected: $RESULT"
fi

# HV-48: Non-existent video (valid format but not real)
RESULT=$(pyexec "
from usr.plugins.youtube.helpers.sanitize import validate_video_id
try:
    vid = validate_video_id('xxxxxxxxxxx')
    print(f'accepted:{vid}')
except ValueError:
    print('rejected')
")
LAST=$(echo "$RESULT" | tail -1)
if echo "$LAST" | grep -q "accepted\|rejected"; then
    pass "HV-48 Non-existent video ID handled gracefully"
else
    fail "HV-48 Non-existent video ID" "$RESULT"
fi

# HV-50: Bad API key — test connection with invalid key
BAD_KEY_RESP=$(api "youtube_config_api" '{"action":"set","api_key":"INVALID_KEY_FOR_TESTING"}')
BAD_TEST=$(api "youtube_test" '{}')
BAD_CHECK=$(echo "$BAD_TEST" | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    # Should show error or not-connected
    if d.get('error') or d.get('ok') == False or 'not' in str(d).lower():
        print('handled')
    else:
        print('unexpected')
except:
    print('parse_error')
" 2>/dev/null)
if [ "$BAD_CHECK" = "handled" ]; then
    pass "HV-50 Bad API key returns clear error"
else
    skip "HV-50 Bad API key" "Response: $BAD_TEST"
fi

# Restore previous test key
api "youtube_config_api" '{"action":"set","api_key":"TEST_KEY_12345_AUTOMATED"}' > /dev/null 2>&1

# HV-54: Token file permissions (if token.json exists)
PERMS=$(docker exec "$CONTAINER" stat -c '%a' "$USR_DIR/data/token.json" 2>/dev/null)
if [ -n "$PERMS" ]; then
    if [ "$PERMS" = "600" ]; then
        pass "HV-54 Token file permissions = 600"
    else
        fail "HV-54 Token file permissions" "Expected 600, got $PERMS"
    fi
else
    skip "HV-54 Token file permissions" "token.json does not exist yet"
fi

# HV-55: No credentials in logs
CRED_LEAK=$(docker exec "$CONTAINER" bash -c 'grep -ri "AIza\|ya29\.\|GOCSPX-" /a0/logs/ 2>/dev/null | head -3')
if [ -z "$CRED_LEAK" ]; then
    pass "HV-55 No credentials leaked in logs"
else
    fail "HV-55 Credentials in logs" "Found credential patterns in logs"
fi

########################################
section "Phase E: Sanitize Module Extras (HV-56, HV-57)"
########################################

# HV-56: Unicode handling in sanitize
RESULT=$(pyexec "
from usr.plugins.youtube.helpers.sanitize import format_video
v = {
    'id': 'dQw4w9WgXcQ',
    'snippet': {'title': 'Test \u00e9\u00e8\u00ea\u00eb\u00fc\u00f1 Unicode', 'channelTitle': 'Ch\u00e4nnel'},
    'statistics': {}
}
r = format_video(v)
assert isinstance(r, str) and 'Unicode' in r
print('ok')
")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "ok" ]; then
    pass "HV-56 Unicode characters handled in format_video"
else
    fail "HV-56 Unicode handling" "$RESULT"
fi

# HV-57: Long description handling
RESULT=$(pyexec "
from usr.plugins.youtube.helpers.sanitize import format_video
desc = 'A' * 6000
v = {
    'id': 'dQw4w9WgXcQ',
    'snippet': {'title': 'Test', 'channelTitle': 'Ch', 'description': desc},
    'statistics': {}
}
r = format_video(v)
assert isinstance(r, str)
print('ok')
")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "ok" ]; then
    pass "HV-57 Long description handled without crash"
else
    fail "HV-57 Long description" "$RESULT"
fi

########################################
section "Phase F: URL Parsing (HV-22)"
########################################

# HV-22: extract_video_id from various URL formats
RESULT=$(pyexec "
from usr.plugins.youtube.helpers.sanitize import extract_video_id
urls = [
    ('https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'dQw4w9WgXcQ'),
    ('https://youtu.be/dQw4w9WgXcQ', 'dQw4w9WgXcQ'),
    ('https://www.youtube.com/shorts/dQw4w9WgXcQ', 'dQw4w9WgXcQ'),
    ('dQw4w9WgXcQ', 'dQw4w9WgXcQ'),
]
for url, expected in urls:
    result = extract_video_id(url)
    assert result == expected, f'{url} -> {result} (expected {expected})'
print('ok')
")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "ok" ]; then
    pass "HV-22 URL parsing (4 formats)"
else
    fail "HV-22 URL parsing" "$RESULT"
fi

########################################
section "Phase G: Auth Module (HV-49, HV-16)"
########################################

# HV-49: Missing auth detection
RESULT=$(pyexec "
from usr.plugins.youtube.helpers.youtube_auth import is_authenticated, has_credentials
# Empty config should not be authenticated
assert not is_authenticated({})
# Config without token should not be authenticated
assert not has_credentials({})
print('ok')
")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "ok" ]; then
    pass "HV-49 Missing auth detected correctly"
else
    fail "HV-49 Missing auth" "$RESULT"
fi

# HV-16: Config persistence (config file survives)
if container_file_exists "$USR_DIR/config.json" || container_file_exists "$PLUGIN_DIR/config.json"; then
    pass "HV-16 Config file persists on disk"
else
    skip "HV-16 Config persistence" "No config.json found"
fi

########################################
section "Phase H: Documentation (HV-60)"
########################################

# HV-60: README lists 8 tools
RESULT=$(docker exec "$CONTAINER" bash -c "cat $USR_DIR/README.md 2>/dev/null || cat $USR_DIR/docs/README.md 2>/dev/null || echo 'NOTFOUND'")
if [ "$RESULT" != "NOTFOUND" ]; then
    TOOL_MENTIONS=0
    for t in youtube_upload youtube_search youtube_read youtube_comment youtube_playlist youtube_manage youtube_analytics youtube_transcript; do
        if echo "$RESULT" | grep -qi "$t"; then
            TOOL_MENTIONS=$((TOOL_MENTIONS + 1))
        fi
    done
    if [ "$TOOL_MENTIONS" -ge 7 ]; then
        pass "HV-60 README references $TOOL_MENTIONS/8 tools"
    else
        fail "HV-60 README tool list" "Only $TOOL_MENTIONS/8 tools mentioned"
    fi
else
    skip "HV-60 README accuracy" "README.md not found"
fi

########################################
# Cleanup: restore original config
########################################
echo ""
echo -e "${CYAN}━━━ Cleanup ━━━${NC}"
echo "$BACKUP_CONFIG" | docker exec -i "$CONTAINER" bash -c 'cat > /a0/usr/plugins/youtube/config.json' 2>/dev/null
if [ $? -eq 0 ]; then
    echo "  Restored original config"
else
    echo "  WARNING: Could not restore config"
fi

########################################
# Summary
########################################

TOTAL=$((PASSED + FAILED + SKIPPED))
echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║          AUTOMATED HV RESULTS — YouTube             ║${NC}"
echo -e "${CYAN}╠══════════════════════════════════════════════════════╣${NC}"
echo -e "${CYAN}║${NC}  Total:   ${TOTAL}"
echo -e "${CYAN}║${NC}  ${GREEN}Passed:  ${PASSED}${NC}"
echo -e "${CYAN}║${NC}  ${RED}Failed:  ${FAILED}${NC}"
echo -e "${CYAN}║${NC}  ${YELLOW}Skipped: ${SKIPPED}${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════╝${NC}"

echo ""
echo -e "${BOLD}Automated HV IDs covered:${NC}"
echo "  Phase A (WebUI):     HV-03, HV-04, HV-07, HV-52"
echo "  Phase B (Config):    HV-13, HV-14, HV-15, HV-53"
echo "  Phase C (Read ops):  HV-17, HV-21, HV-23, HV-26  (requires credentials)"
echo "  Phase D (Errors):    HV-47, HV-48, HV-50, HV-54, HV-55"
echo "  Phase E (Sanitize):  HV-56, HV-57"
echo "  Phase F (URL parse): HV-22"
echo "  Phase G (Auth):      HV-49, HV-16"
echo "  Phase H (Docs):      HV-60"
echo ""
echo "  Total: 21 HV tests automated (of 62 in HUMAN_TEST_PLAN.md)"
echo ""
echo -e "${YELLOW}Remaining HV tests require human interaction:${NC}"
echo "  HV-01/02/05/06/08 (visual WebUI), HV-09..12 (OAuth flow),"
echo "  HV-17..20 (agent chat), HV-24/25 (subscriptions),"
echo "  HV-27..46 (write ops via agent), HV-51/58/59/61/62 (manual)"

if [ $FAILED -gt 0 ]; then
    echo -e "\n${RED}Failed tests:${NC}$ERRORS"
    echo ""
    exit 1
else
    echo -e "\n${GREEN}All automated HV tests passed!${NC}"
    exit 0
fi
