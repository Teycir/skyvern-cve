#!/usr/bin/env bash
# SKY-CDP-01 reproduction.
#
#   ./reproduce_all.sh /path/to/skyvern              # static checks only
#   ./reproduce_all.sh /path/to/skyvern --host IP    # static + live probe
#
# Prints ALL POCS PASSED and exits 0 only if every check shows the finding.
set -u
SRC="${1:-$HOME/Repos/skyvern-audit}"
shift || true
HOST=""
while [ $# -gt 0 ]; do
  case "$1" in
    --host) HOST="${2:-}"; shift 2 ;;
    *) echo "unknown argument: $1"; exit 2 ;;
  esac
done

HERE="$(cd "$(dirname "$0")" && pwd)"
FAIL=0

echo "== static: $SRC"
python3 "$HERE/pocs/check_source.py" "$SRC" || FAIL=1

echo "== runtime: real module, stand-in Chrome"
python3 "$HERE/pocs/repro_bind_auth.py" "$SRC" || FAIL=1

if [ -n "$HOST" ]; then
  echo "== live: $HOST:9222"
  python3 "$HERE/pocs/lan_cdp_probe.py" "$HOST" 9222 || FAIL=1
else
  echo "== live: skipped (pass --host <victim-ip> to run the probe)"
fi

if [ "$FAIL" -eq 0 ]; then
  echo "ALL POCS PASSED"
  exit 0
fi
echo "POCS FAILED"
exit 1
