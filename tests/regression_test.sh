#!/bin/bash
# YouTube Integration Plugin Regression Test Suite
# Runs against a live Agent Zero container with the YouTube plugin installed.
#
# Usage:
#   ./regression_test.sh                    # Test against default (agent-zero-dev on port 50083)
#   ./regression_test.sh <container> <port> # Test against specific container
#
# Requires: curl, python3 (for JSON parsing)

CONTAINER="${1:-agent-zero-dev}"
PORT="${2:-50083}"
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
NC='\033[0m' # No Color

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

# Helper: acquire CSRF token + session cookie from the container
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

# Helper: curl the container's internal API (with CSRF token)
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

# Helper: run Python inside the container
pyexec() {
    echo "$1" | docker exec -i "$CONTAINER" bash -c 'cd /a0 && PYTHONPATH=/a0 PYTHONWARNINGS=ignore /opt/venv-a0/bin/python3 -' 2>&1
}

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║     YouTube Integration Plugin Regression Tests      ║${NC}"
echo -e "${CYAN}║     Container: ${CONTAINER}${NC}"
echo -e "${CYAN}║     Port: ${PORT}${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════╝${NC}"

# ============================================================
section "T1: Container & Plugin Basics"
# ============================================================

# T1.1: Container is running
if docker ps --format '{{.Names}}' | grep -q "^${CONTAINER}$"; then
    pass "T1.1 Container is running"
else
    fail "T1.1 Container is running" "Container '${CONTAINER}' not found"
    echo -e "\n${RED}Cannot proceed without a running container.${NC}"
    exit 1
fi

# T1.2: Plugin directory exists
if docker exec "$CONTAINER" test -d /a0/usr/plugins/youtube; then
    pass "T1.2 Plugin directory exists (/a0/usr/plugins/youtube/)"
else
    fail "T1.2 Plugin directory exists" "/a0/usr/plugins/youtube/ not found"
fi

# T1.3: plugin.yaml exists
if docker exec "$CONTAINER" test -f /a0/usr/plugins/youtube/plugin.yaml; then
    pass "T1.3 plugin.yaml exists"
else
    fail "T1.3 plugin.yaml exists" "File not found"
fi

# T1.4: plugin.yaml name field = "youtube"
YAML_NAME=$(docker exec "$CONTAINER" cat /a0/usr/plugins/youtube/plugin.yaml 2>/dev/null | python3 -c "import sys,yaml; print(yaml.safe_load(sys.stdin).get('name',''))" 2>/dev/null)
if [ "$YAML_NAME" = "youtube" ]; then
    pass "T1.4 plugin.yaml name=youtube"
else
    fail "T1.4 plugin.yaml name" "Expected 'youtube', got '$YAML_NAME'"
fi

# T1.5: helpers directory exists
if docker exec "$CONTAINER" test -d /a0/usr/plugins/youtube/helpers; then
    pass "T1.5 helpers directory exists"
else
    fail "T1.5 helpers directory exists" "Directory not found"
fi

# T1.6: tools directory exists
if docker exec "$CONTAINER" test -d /a0/usr/plugins/youtube/tools; then
    pass "T1.6 tools directory exists"
else
    fail "T1.6 tools directory exists" "Directory not found"
fi

# ============================================================
section "T2: Required Files"
# ============================================================

# T2.1: initialize.py exists
if docker exec "$CONTAINER" test -f /a0/usr/plugins/youtube/initialize.py; then
    pass "T2.1 initialize.py exists"
else
    fail "T2.1 initialize.py exists" "File not found"
fi

# T2.2: default_config.yaml exists
if docker exec "$CONTAINER" test -f /a0/usr/plugins/youtube/default_config.yaml; then
    pass "T2.2 default_config.yaml exists"
else
    fail "T2.2 default_config.yaml exists" "File not found"
fi

# T2.3: youtube_auth.py exists
if docker exec "$CONTAINER" test -f /a0/usr/plugins/youtube/helpers/youtube_auth.py; then
    pass "T2.3 youtube_auth.py exists"
else
    fail "T2.3 youtube_auth.py exists" "File not found"
fi

# T2.4: youtube_client.py exists
if docker exec "$CONTAINER" test -f /a0/usr/plugins/youtube/helpers/youtube_client.py; then
    pass "T2.4 youtube_client.py exists"
else
    fail "T2.4 youtube_client.py exists" "File not found"
fi

# T2.5: sanitize.py exists
if docker exec "$CONTAINER" test -f /a0/usr/plugins/youtube/helpers/sanitize.py; then
    pass "T2.5 sanitize.py exists"
else
    fail "T2.5 sanitize.py exists" "File not found"
fi

# T2.6: Config API exists
if docker exec "$CONTAINER" test -f /a0/usr/plugins/youtube/api/youtube_config_api.py; then
    pass "T2.6 Config API (youtube_config_api.py) exists"
else
    fail "T2.6 Config API exists" "File not found"
fi

# T2.7: Test API exists
if docker exec "$CONTAINER" test -f /a0/usr/plugins/youtube/api/youtube_test.py; then
    pass "T2.7 Test API (youtube_test.py) exists"
else
    fail "T2.7 Test API exists" "File not found"
fi

# ============================================================
section "T3: Python Imports"
# ============================================================

# T3.1: youtube_auth imports clean
RESULT=$(pyexec "from usr.plugins.youtube.helpers.youtube_auth import *; print('ok')")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "ok" ]; then
    pass "T3.1 youtube_auth imports clean"
else
    fail "T3.1 youtube_auth imports" "$RESULT"
fi

# T3.2: youtube_client imports clean
RESULT=$(pyexec "from usr.plugins.youtube.helpers.youtube_client import *; print('ok')")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "ok" ]; then
    pass "T3.2 youtube_client imports clean"
else
    fail "T3.2 youtube_client imports" "$RESULT"
fi

# T3.3: sanitize imports clean
RESULT=$(pyexec "from usr.plugins.youtube.helpers.sanitize import *; print('ok')")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "ok" ]; then
    pass "T3.3 sanitize imports clean"
else
    fail "T3.3 sanitize imports" "$RESULT"
fi

# T3.4: All tools import clean
RESULT=$(pyexec "
import importlib, glob, os
tool_files = glob.glob('/a0/usr/plugins/youtube/tools/*.py')
tool_files = [f for f in tool_files if '__pycache__' not in f and '__init__' not in f]
all_ok = True
for f in tool_files:
    name = os.path.splitext(os.path.basename(f))[0]
    try:
        mod = importlib.import_module(f'plugins.youtube.tools.{name}')
    except Exception as e:
        all_ok = False
        print(f'IMPORT_ERROR:{name}:{e}')
if all_ok:
    print('ALL_IMPORTS')
")
if echo "$RESULT" | grep -q "ALL_IMPORTS"; then
    pass "T3.4 All tools import clean"
else
    fail "T3.4 Tool imports" "$RESULT"
fi

# ============================================================
section "T4: CSRF Enforcement"
# ============================================================

# T4.1: Config API rejects no-CSRF
RESULT=$(docker exec "$CONTAINER" curl -s -X POST "http://localhost/api/plugins/youtube/youtube_config_api" \
    -H "Content-Type: application/json" \
    -d '{"action":"get"}' 2>/dev/null)
STATUS=$(echo "$RESULT" | python3 -c "
import sys,json
try:
    d=json.load(sys.stdin)
    print(d.get('error',''))
except:
    print('blocked')
" 2>/dev/null)
if [ -n "$STATUS" ]; then
    pass "T4.1 Config API rejects no-CSRF"
else
    fail "T4.1 Config API CSRF rejection" "Request was not rejected"
fi

# T4.2: Test API rejects no-CSRF
RESULT=$(docker exec "$CONTAINER" curl -s -X POST "http://localhost/api/plugins/youtube/youtube_test" \
    -H "Content-Type: application/json" \
    -d '{}' 2>/dev/null)
STATUS=$(echo "$RESULT" | python3 -c "
import sys,json
try:
    d=json.load(sys.stdin)
    print(d.get('error',''))
except:
    print('blocked')
" 2>/dev/null)
if [ -n "$STATUS" ]; then
    pass "T4.2 Test API rejects no-CSRF"
else
    fail "T4.2 Test API CSRF rejection" "Request was not rejected"
fi

# T4.3: Config API accepts CSRF
setup_csrf
RESULT=$(api "youtube_config_api" '{"action":"get"}')
HAS_ERROR=$(echo "$RESULT" | python3 -c "
import sys,json
try:
    d=json.load(sys.stdin)
    print('csrf_error' if 'csrf' in str(d.get('error','')).lower() else 'ok')
except:
    print('parse_error')
" 2>/dev/null)
if [ "$HAS_ERROR" = "ok" ]; then
    pass "T4.3 Config API accepts CSRF"
else
    fail "T4.3 Config API with CSRF" "$RESULT"
fi

# T4.4: Test API accepts CSRF
RESULT=$(api "youtube_test" '{}')
HAS_ERROR=$(echo "$RESULT" | python3 -c "
import sys,json
try:
    d=json.load(sys.stdin)
    print('csrf_error' if 'csrf' in str(d.get('error','')).lower() else 'ok')
except:
    print('parse_error')
" 2>/dev/null)
if [ "$HAS_ERROR" = "ok" ]; then
    pass "T4.4 Test API accepts CSRF"
else
    fail "T4.4 Test API with CSRF" "$RESULT"
fi

# ============================================================
section "T5: Config API"
# ============================================================

# T5.1: GET returns config dict
RESULT=$(api "youtube_config_api" '{"action":"get"}')
IS_DICT=$(echo "$RESULT" | python3 -c "
import sys,json
try:
    d=json.load(sys.stdin)
    print('ok' if isinstance(d, dict) else 'not_dict')
except:
    print('parse_error')
" 2>/dev/null)
if [ "$IS_DICT" = "ok" ]; then
    pass "T5.1 Config API GET returns dict"
else
    fail "T5.1 Config API GET" "$RESULT"
fi

# T5.2: Has _auth_status field
HAS_AUTH=$(echo "$RESULT" | python3 -c "
import sys,json
d=json.load(sys.stdin)
print('ok' if '_auth_status' in d else 'missing')
" 2>/dev/null)
if [ "$HAS_AUTH" = "ok" ]; then
    pass "T5.2 Config has _auth_status field"
else
    fail "T5.2 _auth_status field" "Not found in config response"
fi

# T5.3: Has _has_credentials field
HAS_CRED=$(echo "$RESULT" | python3 -c "
import sys,json
d=json.load(sys.stdin)
print('ok' if '_has_credentials' in d else 'missing')
" 2>/dev/null)
if [ "$HAS_CRED" = "ok" ]; then
    pass "T5.3 Config has _has_credentials field"
else
    fail "T5.3 _has_credentials field" "Not found in config response"
fi

# T5.4: SET action writes config
RESULT=$(api "youtube_config_api" '{"action":"set","default_privacy":"private","region_code":"US"}')
SET_OK=$(echo "$RESULT" | python3 -c "
import sys,json
try:
    d=json.load(sys.stdin)
    print('ok' if d.get('ok') else 'fail')
except:
    print('parse_error')
" 2>/dev/null)
if [ "$SET_OK" = "ok" ]; then
    pass "T5.4 Config API SET writes config"
else
    fail "T5.4 Config API SET" "$RESULT"
fi

# ============================================================
section "T6: Tool Registration"
# ============================================================

# T6.1: plugin.yaml can be parsed
RESULT=$(pyexec "
import yaml
with open('/a0/usr/plugins/youtube/plugin.yaml') as f:
    d = yaml.safe_load(f)
print('ok' if d.get('name') == 'youtube' else 'fail')
")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "ok" ]; then
    pass "T6.1 plugin.yaml parses correctly"
else
    fail "T6.1 plugin.yaml parse" "$RESULT"
fi

# T6.2: tools directory has 8 .py files
TOOL_COUNT=$(docker exec "$CONTAINER" bash -c 'ls /a0/usr/plugins/youtube/tools/*.py 2>/dev/null | grep -v __pycache__ | wc -l')
if [ "$TOOL_COUNT" -eq 8 ]; then
    pass "T6.2 tools/ has 8 .py files ($TOOL_COUNT found)"
else
    fail "T6.2 tools/ file count" "Expected 8, got $TOOL_COUNT"
fi

# T6.3: No bare print() in tools
BARE_PRINTS=$(docker exec "$CONTAINER" bash -c 'grep -rn "^\s*print(" /a0/usr/plugins/youtube/tools/*.py 2>/dev/null | grep -v __pycache__ | grep -v "# debug" | wc -l')
if [ "$BARE_PRINTS" -eq 0 ]; then
    pass "T6.3 No bare print() in tools/"
else
    fail "T6.3 Bare print() in tools/" "$BARE_PRINTS occurrences found"
fi

# T6.4: requires_csrf on all API handlers
RESULT=$(pyexec "
import ast, os, glob
api_dir = '/a0/usr/plugins/youtube/api'
files = glob.glob(api_dir + '/*.py')
all_csrf = True
for f in files:
    if '__pycache__' in f:
        continue
    src = open(f).read()
    if 'class ' in src and 'ApiHandler' in src:
        if 'requires_csrf' not in src or 'return False' in src:
            all_csrf = False
            print(f'MISSING:{os.path.basename(f)}')
if all_csrf:
    print('ALL_CSRF')
")
if echo "$RESULT" | grep -q "ALL_CSRF"; then
    pass "T6.4 All API handlers have requires_csrf"
else
    fail "T6.4 CSRF on API handlers" "$RESULT"
fi

# T6.5: All tools subclass Tool
RESULT=$(pyexec "
import os, importlib, glob
tool_files = glob.glob('/a0/usr/plugins/youtube/tools/*.py')
tool_files = [f for f in tool_files if '__pycache__' not in f and '__init__' not in f]
all_ok = True
for f in tool_files:
    name = os.path.splitext(os.path.basename(f))[0]
    try:
        mod = importlib.import_module(f'plugins.youtube.tools.{name}')
        has_tool = any(
            isinstance(getattr(mod, attr), type) and
            hasattr(getattr(mod, attr), 'execute')
            for attr in dir(mod)
            if not attr.startswith('_')
        )
        if not has_tool:
            all_ok = False
            print(f'NO_TOOL_CLASS:{name}')
    except Exception as e:
        all_ok = False
        print(f'IMPORT_ERROR:{name}:{e}')
if all_ok:
    print('ALL_TOOLS')
")
if echo "$RESULT" | grep -q "ALL_TOOLS"; then
    pass "T6.5 All tools have class subclassing Tool"
else
    fail "T6.5 Tool class check" "$RESULT"
fi

# ============================================================
section "T7: WebUI Files"
# ============================================================

# T7.1: main.html exists
if docker exec "$CONTAINER" test -f /a0/usr/plugins/youtube/webui/main.html; then
    pass "T7.1 webui/main.html exists"
else
    fail "T7.1 webui/main.html" "File not found"
fi

# T7.2: config.html exists
if docker exec "$CONTAINER" test -f /a0/usr/plugins/youtube/webui/config.html; then
    pass "T7.2 webui/config.html exists"
else
    fail "T7.2 webui/config.html" "File not found"
fi

# T7.3: main.html uses data-yt= attributes
DATA_ATTRS=$(docker exec "$CONTAINER" grep -c 'data-yt=' /a0/usr/plugins/youtube/webui/main.html 2>/dev/null)
if [ "$DATA_ATTRS" -ge 3 ]; then
    pass "T7.3 main.html uses data-yt= attributes ($DATA_ATTRS found)"
else
    fail "T7.3 main.html data-yt attributes" "Expected >= 3, got $DATA_ATTRS"
fi

# T7.4: config.html uses data-yt= attributes
DATA_ATTRS=$(docker exec "$CONTAINER" grep -c 'data-yt=' /a0/usr/plugins/youtube/webui/config.html 2>/dev/null)
if [ "$DATA_ATTRS" -ge 3 ]; then
    pass "T7.4 config.html uses data-yt= attributes ($DATA_ATTRS found)"
else
    fail "T7.4 config.html data-yt attributes" "Expected >= 3, got $DATA_ATTRS"
fi

# T7.5: main.html uses globalThis.fetchApi
FETCH_API=$(docker exec "$CONTAINER" grep -c 'globalThis.fetchApi' /a0/usr/plugins/youtube/webui/main.html 2>/dev/null)
if [ "$FETCH_API" -ge 1 ]; then
    pass "T7.5 main.html uses globalThis.fetchApi"
else
    fail "T7.5 main.html fetchApi" "globalThis.fetchApi not found"
fi

# T7.6: config.html uses globalThis.fetchApi
FETCH_API=$(docker exec "$CONTAINER" grep -c 'globalThis.fetchApi' /a0/usr/plugins/youtube/webui/config.html 2>/dev/null)
if [ "$FETCH_API" -ge 1 ]; then
    pass "T7.6 config.html uses globalThis.fetchApi"
else
    fail "T7.6 config.html fetchApi" "globalThis.fetchApi not found"
fi

# ============================================================
section "T8: Prompt Files"
# ============================================================

# T8.1: tool_group.md exists
if docker exec "$CONTAINER" test -f /a0/usr/plugins/youtube/prompts/agent.system.tool_group.md; then
    pass "T8.1 agent.system.tool_group.md exists"
else
    fail "T8.1 agent.system.tool_group.md" "File not found"
fi

# T8.2: At least 8 agent.system.tool.*.md files
PROMPT_COUNT=$(docker exec "$CONTAINER" bash -c 'ls /a0/usr/plugins/youtube/prompts/agent.system.tool.*.md 2>/dev/null | wc -l')
if [ "$PROMPT_COUNT" -ge 8 ]; then
    pass "T8.2 At least 8 prompt files ($PROMPT_COUNT found)"
else
    fail "T8.2 Prompt file count" "Expected >= 8, got $PROMPT_COUNT"
fi

# T8.3: All prompt files contain JSON examples
RESULT=$(pyexec "
import glob, os
prompts = glob.glob('/a0/usr/plugins/youtube/prompts/agent.system.tool.*.md')
missing = []
for p in prompts:
    content = open(p).read()
    if '{' not in content or '}' not in content:
        missing.append(os.path.basename(p))
if missing:
    print('MISSING_JSON:' + ','.join(missing))
else:
    print('ALL_HAVE_JSON')
")
if echo "$RESULT" | grep -q "ALL_HAVE_JSON"; then
    pass "T8.3 All prompt files contain JSON examples"
else
    fail "T8.3 Prompt JSON examples" "$RESULT"
fi

# T8.4: No stale youtube_example prompt
if docker exec "$CONTAINER" test -f /a0/usr/plugins/youtube/prompts/agent.system.tool.youtube_example.md; then
    fail "T8.4 No stale example prompt" "agent.system.tool.youtube_example.md should be removed"
else
    pass "T8.4 No stale example prompt"
fi

# ============================================================
section "T9: Sanitize Module"
# ============================================================

# T9.1: validate_video_id works
RESULT=$(pyexec "
from usr.plugins.youtube.helpers.sanitize import validate_video_id
print(validate_video_id('dQw4w9WgXcQ'))
")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "dQw4w9WgXcQ" ]; then
    pass "T9.1 validate_video_id accepts valid ID"
else
    fail "T9.1 validate_video_id" "$RESULT"
fi

# T9.2: validate_video_id rejects invalid
RESULT=$(pyexec "
from usr.plugins.youtube.helpers.sanitize import validate_video_id
try:
    validate_video_id('bad')
    print('no_error')
except ValueError:
    print('raised')
")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "raised" ]; then
    pass "T9.2 validate_video_id rejects invalid ID"
else
    fail "T9.2 validate_video_id rejection" "$RESULT"
fi

# T9.3: extract_video_id from URL
RESULT=$(pyexec "
from usr.plugins.youtube.helpers.sanitize import extract_video_id
print(extract_video_id('https://www.youtube.com/watch?v=dQw4w9WgXcQ'))
")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "dQw4w9WgXcQ" ]; then
    pass "T9.3 extract_video_id from full URL"
else
    fail "T9.3 extract_video_id URL" "$RESULT"
fi

# T9.4: extract_video_id from short URL
RESULT=$(pyexec "
from usr.plugins.youtube.helpers.sanitize import extract_video_id
print(extract_video_id('https://youtu.be/dQw4w9WgXcQ'))
")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "dQw4w9WgXcQ" ]; then
    pass "T9.4 extract_video_id from short URL"
else
    fail "T9.4 extract_video_id short URL" "$RESULT"
fi

# T9.5: validate_channel_id works
RESULT=$(pyexec "
from usr.plugins.youtube.helpers.sanitize import validate_channel_id
try:
    validate_channel_id('UCxxxxxxxxxxxxxxxxxxxxxxxxx')
    print('error')
except ValueError:
    print('ok')
" 2>/dev/null)
# UC + 22 chars test (the example above is invalid length, should fail)
RESULT=$(pyexec "
from usr.plugins.youtube.helpers.sanitize import validate_channel_id
print(validate_channel_id('UC' + 'a' * 22))
")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "UCaaaaaaaaaaaaaaaaaaaaaa" ]; then
    pass "T9.5 validate_channel_id accepts valid ID"
else
    fail "T9.5 validate_channel_id" "$RESULT"
fi

# T9.6: format_video returns string
RESULT=$(pyexec "
from usr.plugins.youtube.helpers.sanitize import format_video
v = {'id': 'dQw4w9WgXcQ', 'snippet': {'title': 'Test', 'channelTitle': 'Ch'}, 'statistics': {}}
r = format_video(v)
print('ok' if isinstance(r, str) and 'Test' in r else 'fail')
")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "ok" ]; then
    pass "T9.6 format_video returns formatted string"
else
    fail "T9.6 format_video" "$RESULT"
fi

# T9.7: extract_video_id from shorts URL
RESULT=$(pyexec "
from usr.plugins.youtube.helpers.sanitize import extract_video_id
print(extract_video_id('https://www.youtube.com/shorts/dQw4w9WgXcQ'))
")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "dQw4w9WgXcQ" ]; then
    pass "T9.7 extract_video_id from shorts URL"
else
    fail "T9.7 extract_video_id shorts" "$RESULT"
fi

# ============================================================
section "T10: Security"
# ============================================================

# T10.1: No hardcoded credentials in Python files
RESULT=$(docker exec "$CONTAINER" bash -c '
    grep -rn "AIza\|ya29\.\|GOCSPX-\|client_secret.*[A-Za-z0-9_-]\{20,\}" \
        /a0/usr/plugins/youtube/helpers/*.py \
        /a0/usr/plugins/youtube/tools/*.py \
        /a0/usr/plugins/youtube/api/*.py 2>/dev/null | \
    grep -v __pycache__ | grep -v "# example" | grep -v "# placeholder" | wc -l
')
if [ "$RESULT" -eq 0 ]; then
    pass "T10.1 No hardcoded credentials in Python files"
else
    fail "T10.1 Hardcoded credentials" "$RESULT matches found"
fi

# T10.2: .gitignore covers credentials.json and token.json
CRED_IGNORED=$(docker exec "$CONTAINER" bash -c 'grep -c "credentials.json\|token.json" /a0/usr/plugins/youtube/.gitignore 2>/dev/null')
if [ "$CRED_IGNORED" -ge 2 ]; then
    pass "T10.2 .gitignore covers credentials.json and token.json"
else
    fail "T10.2 .gitignore coverage" "credentials.json/token.json not in .gitignore"
fi

# T10.3: All API handlers return True from requires_csrf
RESULT=$(pyexec "
import warnings; warnings.filterwarnings('ignore')
import importlib
apis = [
    'plugins.youtube.api.youtube_config_api',
    'plugins.youtube.api.youtube_test',
]
all_csrf = True
for api_mod in apis:
    mod = importlib.import_module(api_mod)
    for name in dir(mod):
        cls = getattr(mod, name)
        if isinstance(cls, type) and hasattr(cls, 'requires_csrf'):
            if not cls.requires_csrf():
                all_csrf = False
                print(f'FALSE_CSRF:{api_mod}.{name}')
if all_csrf:
    print('ALL_CSRF')
")
if echo "$RESULT" | grep -q "ALL_CSRF"; then
    pass "T10.3 All API handlers return True from requires_csrf"
else
    fail "T10.3 requires_csrf check" "$RESULT"
fi

# T10.4: No bare print() in helpers/ or api/
BARE_PRINTS=$(docker exec "$CONTAINER" bash -c '
    grep -rn "^\s*print(" \
        /a0/usr/plugins/youtube/helpers/*.py \
        /a0/usr/plugins/youtube/api/*.py 2>/dev/null | \
    grep -v __pycache__ | grep -v "# debug" | wc -l
')
if [ "$BARE_PRINTS" -eq 0 ]; then
    pass "T10.4 No bare print() in helpers/ or api/"
else
    fail "T10.4 Bare print() in helpers/api" "$BARE_PRINTS occurrences found"
fi

# T10.5: data/ in .gitignore
DATA_IGNORED=$(docker exec "$CONTAINER" bash -c 'grep -c "^data/" /a0/usr/plugins/youtube/.gitignore 2>/dev/null')
if [ "$DATA_IGNORED" -ge 1 ]; then
    pass "T10.5 data/ directory in .gitignore"
else
    fail "T10.5 data/ in .gitignore" "data/ not excluded"
fi

# ============================================================
section "T11: Skills"
# ============================================================

EXPECTED_SKILLS="youtube-upload youtube-research youtube-engage youtube-manage"

# T11.1: All 4 skill directories exist
SKILL_COUNT=$(docker exec "$CONTAINER" bash -c 'ls -d /a0/usr/plugins/youtube/skills/youtube-*/ 2>/dev/null | wc -l')
if [ "$SKILL_COUNT" -eq 4 ]; then
    pass "T11.1 All 4 skill directories exist"
else
    fail "T11.1 Skill directories" "Expected 4, found $SKILL_COUNT"
fi

# T11.2: Every skill has a SKILL.md file
MISSING_SKILLS=""
for skill in $EXPECTED_SKILLS; do
    if ! docker exec "$CONTAINER" test -f "/a0/usr/plugins/youtube/skills/$skill/SKILL.md"; then
        MISSING_SKILLS="$MISSING_SKILLS $skill"
    fi
done
if [ -z "$MISSING_SKILLS" ]; then
    pass "T11.2 Every skill has a SKILL.md file"
else
    fail "T11.2 Missing SKILL.md" "Missing:$MISSING_SKILLS"
fi

# T11.3: Every SKILL.md has valid YAML frontmatter (starts with ---)
BAD_FRONTMATTER=""
for skill in $EXPECTED_SKILLS; do
    FIRST_LINE=$(docker exec "$CONTAINER" head -1 "/a0/usr/plugins/youtube/skills/$skill/SKILL.md" 2>/dev/null)
    if [ "$FIRST_LINE" != "---" ]; then
        BAD_FRONTMATTER="$BAD_FRONTMATTER $skill"
    fi
done
if [ -z "$BAD_FRONTMATTER" ]; then
    pass "T11.3 All SKILL.md files have YAML frontmatter"
else
    fail "T11.3 Bad frontmatter" "Missing ---:$BAD_FRONTMATTER"
fi

# T11.4: Every SKILL.md has required fields (name, triggers, allowed_tools)
MISSING_FIELDS=""
for skill in $EXPECTED_SKILLS; do
    FILE="/a0/usr/plugins/youtube/skills/$skill/SKILL.md"
    for field in "name:" "triggers:" "allowed_tools:"; do
        if ! docker exec "$CONTAINER" grep -q "$field" "$FILE" 2>/dev/null; then
            MISSING_FIELDS="$MISSING_FIELDS $skill/$field"
        fi
    done
done
if [ -z "$MISSING_FIELDS" ]; then
    pass "T11.4 All SKILL.md files have required fields (name, triggers, allowed_tools)"
else
    fail "T11.4 Missing fields" "$MISSING_FIELDS"
fi

# T11.5: All allowed_tools reference real tools
BAD_TOOLS=$(docker exec "$CONTAINER" bash -c '
REAL_TOOLS=$(ls /a0/usr/plugins/youtube/tools/*.py 2>/dev/null | while read f; do basename "$f" .py; done)
BAD=""
for skill in youtube-upload youtube-research youtube-engage youtube-manage; do
    FILE="/a0/usr/plugins/youtube/skills/$skill/SKILL.md"
    ALLOWED=$(sed -n "/^allowed_tools:/,/^[a-z]/p" "$FILE" 2>/dev/null | grep "  - " | sed "s/  - //" | tr -d "\"" | tr -d "\r")
    for tool in $ALLOWED; do
        tool=$(echo "$tool" | tr -d " ")
        if ! echo "$REAL_TOOLS" | grep -q "^${tool}$"; then
            BAD="$BAD $skill->$tool"
        fi
    done
done
echo "$BAD"
')
if [ -z "$(echo "$BAD_TOOLS" | tr -d ' ')" ]; then
    pass "T11.5 All allowed_tools reference existing tool files"
else
    fail "T11.5 Invalid tool references" "$BAD_TOOLS"
fi

# ============================================================
section "T12: Auth Module"
# ============================================================

# T12.1: get_youtube_config function exists
RESULT=$(pyexec "from usr.plugins.youtube.helpers.youtube_auth import get_youtube_config; print('ok')")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "ok" ]; then
    pass "T12.1 get_youtube_config function exists"
else
    fail "T12.1 get_youtube_config" "$RESULT"
fi

# T12.2: is_authenticated function exists
RESULT=$(pyexec "from usr.plugins.youtube.helpers.youtube_auth import is_authenticated; print('ok')")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "ok" ]; then
    pass "T12.2 is_authenticated function exists"
else
    fail "T12.2 is_authenticated" "$RESULT"
fi

# T12.3: build_service function exists
RESULT=$(pyexec "from usr.plugins.youtube.helpers.youtube_auth import build_service; print('ok')")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "ok" ]; then
    pass "T12.3 build_service function exists"
else
    fail "T12.3 build_service" "$RESULT"
fi

# T12.4: YOUTUBE_SCOPES is defined
RESULT=$(pyexec "
from usr.plugins.youtube.helpers.youtube_auth import YOUTUBE_SCOPES
print('ok' if len(YOUTUBE_SCOPES) >= 4 else 'fail')
")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "ok" ]; then
    pass "T12.4 YOUTUBE_SCOPES has 4+ entries"
else
    fail "T12.4 YOUTUBE_SCOPES" "$RESULT"
fi

# T12.5: YouTubeClient class exists
RESULT=$(pyexec "from usr.plugins.youtube.helpers.youtube_client import YouTubeClient; print('ok')")
LAST=$(echo "$RESULT" | tail -1)
if [ "$LAST" = "ok" ]; then
    pass "T12.5 YouTubeClient class exists"
else
    fail "T12.5 YouTubeClient" "$RESULT"
fi

# ============================================================
# Summary
# ============================================================
echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║                  TEST RESULTS                       ║${NC}"
echo -e "${CYAN}╠══════════════════════════════════════════════════════╣${NC}"
TOTAL=$((PASSED + FAILED + SKIPPED))
echo -e "${CYAN}║${NC}  Total:   ${TOTAL}"
echo -e "${CYAN}║${NC}  ${GREEN}Passed:  ${PASSED}${NC}"
echo -e "${CYAN}║${NC}  ${RED}Failed:  ${FAILED}${NC}"
echo -e "${CYAN}║${NC}  ${YELLOW}Skipped: ${SKIPPED}${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════╝${NC}"

if [ "$FAILED" -gt 0 ]; then
    echo -e "\n${RED}Failed tests:${NC}${ERRORS}"
fi

echo ""
if [ "$FAILED" -eq 0 ]; then
    echo -e "${GREEN}All tests passed!${NC}"
    exit 0
else
    echo -e "${RED}${FAILED} test(s) failed.${NC}"
    exit 1
fi
