#!/usr/bin/env bash
# SKY-CDP-01 reproduction — one command, no arguments needed.
#
#   ./reproduce_all.sh                     # fetch the pinned commit, build a venv, run all checks
#   ./reproduce_all.sh /path/to/skyvern    # use an existing checkout (must be the pinned commit)
#   ./reproduce_all.sh --host 192.168.1.20 # light probe of a live `skyvern browser serve`
#   ./reproduce_all.sh --real 192.168.1.20 # drive a live serve: cookie read + navigation
#   ./reproduce_all.sh --refresh           # re-fetch the pinned commit, discarding a stale checkout
#
# Prints ALL POCS PASSED and exits 0 only if every check shows the finding.
set -u

HERE="$(cd "$(dirname "$0")" && pwd)"
SRC=""
HOST=""
REAL=""
REFRESH=0
# The full hash, so the checkout cannot drift with the default branch.
PIN="8527dea885499bfc6022639c449423349c804cbe"
REPO="https://github.com/Skyvern-AI/skyvern.git"

while [ $# -gt 0 ]; do
  case "$1" in
    --host) HOST="${2:-}"; shift 2 ;;
    --real) REAL="${2:-}"; shift 2 ;;
    --refresh) REFRESH=1; shift ;;
    --help|-h) sed -n '2,10p' "$0"; exit 0 ;;
    *) SRC="$1"; shift ;;
  esac
done

FAIL=0

if [ -z "$SRC" ]; then
  SRC="${SKYVERN_SRC:-/tmp/skyvern-${PIN:0:7}}"
fi

if [ "$REFRESH" -eq 1 ] && [ -d "$SRC" ]; then
  echo "== refresh: removing $SRC"
  rm -rf "$SRC"
fi

# Fetch exactly the pinned commit (a plain --depth 1 clone takes the branch head,
# which is not necessarily the audited revision).
if [ ! -d "$SRC/.git" ]; then
  echo "== fetch: Skyvern $PIN into $SRC"
  mkdir -p "$SRC"
  git -C "$SRC" init -q || { echo "FAIL  git init"; exit 1; }
  git -C "$SRC" remote add origin "$REPO" 2>/dev/null || true
  if ! git -C "$SRC" fetch -q --depth 1 origin "$PIN"; then
    echo "FAIL  cannot fetch $PIN (network, or the commit is gone)"
    exit 1
  fi
  git -C "$SRC" checkout -q FETCH_HEAD || { echo "FAIL  checkout"; exit 1; }
fi

HEAD="$(git -C "$SRC" rev-parse HEAD 2>/dev/null || echo none)"
if [ "$HEAD" != "$PIN" ]; then
  echo "FAIL  source is at $HEAD, the audit is at $PIN"
  echo "      rerun with --refresh, or pass a checkout of $PIN"
  exit 1
fi
echo "== source: $SRC @ $HEAD (pinned, verified)"

# Virtualenv with the module's three third-party imports.
VENV="${SKYVENV:-$HERE/.venv}"
if [ ! -x "$VENV/bin/python" ]; then
  echo "== venv: $VENV"
  python3 -m venv "$VENV" || { echo "FAIL  python3 -m venv failed"; exit 1; }
  "$VENV/bin/pip" install -q -r "$HERE/pocs/requirements.txt" || {
    echo "FAIL  pip install failed"; exit 1; }
fi
PY="$VENV/bin/python"

# Checks.
echo "== static: the code still has the finding"
"$PY" "$HERE/pocs/check_source.py" "$SRC" || FAIL=1

echo "== runtime: the real module, stand-in Chrome, no auth"
"$PY" "$HERE/pocs/repro_bind_auth.py" "$SRC" || FAIL=1

if [ -n "$HOST" ]; then
  echo "== live: $HOST:9222"
  "$PY" "$HERE/pocs/lan_cdp_probe.py" "$HOST" 9222 || FAIL=1
else
  echo "== live: skipped (add --host <victim-ip> for a real browser serve)"
fi

if [ -n "$REAL" ]; then
  echo "== real: $REAL:9222 (cookie read + navigation through the live proxy)"
  "$PY" "$HERE/pocs/real_cli_probe.py" "$REAL" 9222 || FAIL=1
fi

if [ "$FAIL" -eq 0 ]; then
  echo "ALL POCS PASSED"
  exit 0
fi
echo "POCS FAILED"
exit 1
