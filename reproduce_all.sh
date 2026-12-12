#!/usr/bin/env bash
# SKY-CDP-01 reproduction — one command, no arguments needed.
#
#   ./reproduce_all.sh                     # clone Skyvern, build a venv, run all checks
#   ./reproduce_all.sh /path/to/skyvern    # use an existing checkout
#   ./reproduce_all.sh --host 192.168.1.20 # also probe a live `skyvern browser serve`
#
# Prints ALL POCS PASSED and exits 0 only if every check shows the finding.
set -u

HERE="$(cd "$(dirname "$0")" && pwd)"
SRC=""
HOST=""
NO_CLONE=0
SKYVERN_COMMIT="8527dea"

while [ $# -gt 0 ]; do
  case "$1" in
    --host) HOST="${2:-}"; shift 2 ;;
    --no-clone) NO_CLONE=1; shift ;;
    --help|-h) sed -n '2,9p' "$0"; exit 0 ;;
    *) SRC="$1"; shift ;;
  esac
done

FAIL=0

# 1. Source: use the argument, then $SKYVERN_SRC, then a pinned clone in /tmp.
if [ -z "$SRC" ]; then
  SRC="${SKYVERN_SRC:-/tmp/skyvern-$SKYVERN_COMMIT}"
fi
if [ ! -f "$SRC/skyvern/cli/core/unified_server.py" ]; then
  if [ "$NO_CLONE" -eq 1 ]; then
    echo "FAIL  source not found at $SRC and --no-clone was given"
    exit 1
  fi
  echo "== clone: Skyvern into $SRC"
  if ! git clone -q --depth 1 https://github.com/Skyvern-AI/skyvern.git "$SRC"; then
    echo "FAIL  clone failed — check the network, or pass an existing checkout path"
    exit 1
  fi
fi
echo "== source: $SRC"

# 2. Virtualenv with the module's three third-party imports.
VENV="${SKYVENV:-$HERE/.venv}"
if [ ! -x "$VENV/bin/python" ]; then
  echo "== venv: $VENV"
  python3 -m venv "$VENV" || { echo "FAIL  python3 -m venv failed"; exit 1; }
  "$VENV/bin/pip" install -q -r "$HERE/pocs/requirements.txt" || {
    echo "FAIL  pip install failed"; exit 1; }
fi
PY="$VENV/bin/python"

# 3. Checks.
echo "== static: the code still has the four properties"
"$PY" "$HERE/pocs/check_source.py" "$SRC" || FAIL=1

echo "== runtime: the real module, stand-in Chrome, no auth"
"$PY" "$HERE/pocs/repro_bind_auth.py" "$SRC" || FAIL=1

if [ -n "$HOST" ]; then
  echo "== live: $HOST:9222"
  "$PY" "$HERE/pocs/lan_cdp_probe.py" "$HOST" 9222 || FAIL=1
else
  echo "== live: skipped (add --host <victim-ip> for a real browser serve)"
fi

if [ "$FAIL" -eq 0 ]; then
  echo "ALL POCS PASSED"
  exit 0
fi
echo "POCS FAILED"
exit 1
