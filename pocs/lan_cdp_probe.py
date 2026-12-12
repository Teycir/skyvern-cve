#!/usr/bin/env python3
"""SKY-CDP-01 live probe.

From a host that can reach a machine running `skyvern browser serve`, this
shows that the CDP proxy answers with no credential. It reads, it does not
write: `/json/version`, `/json/list`, and one WebSocket handshake.

Exits 0 only if all of these hold:
  1. GET /json/version returns 200 JSON with a Browser field, no x-api-key.
  2. GET /json/list returns 200 JSON, no x-api-key.
  3. If a target id is present, the /devtools/... WebSocket upgrade returns 101.

Usage: lan_cdp_probe.py <host> [port]
"""

from __future__ import annotations

import base64
import json
import os
import socket
import sys
import urllib.request


def http_json(url: str, timeout: float = 5.0) -> tuple[int, object]:
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 - probe target is given by the user
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception as e:  # noqa: BLE001
        return 0, str(e)


def ws_upgrade(host: str, port: int, path: str, timeout: float = 5.0) -> tuple[bool, str]:
    key = base64.b64encode(os.urandom(16)).decode()
    req = (
        f"GET {path} HTTP/1.1\r\n"
        f"Host: {host}:{port}\r\n"
        "Upgrade: websocket\r\n"
        "Connection: Upgrade\r\n"
        f"Sec-WebSocket-Key: {key}\r\n"
        "Sec-WebSocket-Version: 13\r\n"
        "\r\n"
    )
    try:
        with socket.create_connection((host, port), timeout=timeout) as s:
            s.sendall(req.encode())
            head = s.recv(4096).decode("latin-1", "replace")
    except Exception as e:  # noqa: BLE001
        return False, str(e)
    first = head.splitlines()[0] if head else ""
    return " 101 " in first, first


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__.strip())
        return 2
    host = sys.argv[1]
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 9222
    base = f"http://{host}:{port}"
    failures = 0
    target_path = None

    code, body = http_json(f"{base}/json/version")
    if code == 200 and isinstance(body, dict) and "Browser" in body:
        print(f"PASS 1: GET /json/version -> 200 {body.get('Browser')!r} with no x-api-key")
    else:
        print(f"FAIL 1: GET /json/version -> {code} {body!r}")
        failures += 1

    code, body = http_json(f"{base}/json/list")
    if code == 200 and isinstance(body, list):
        print(f"PASS 2: GET /json/list -> 200, {len(body)} target(s), no x-api-key")
        for item in body:
            url = (item or {}).get("webSocketDebuggerUrl") or ""
            if "/devtools/" in url:
                target_path = url[url.index("/devtools/") :]
                break
    else:
        print(f"FAIL 2: GET /json/list -> {code} {body!r}")
        failures += 1

    if target_path:
        upgraded, line = ws_upgrade(host, port, target_path)
        if upgraded:
            print(f"PASS 3: WebSocket upgrade {target_path} -> {line}")
        else:
            print(f"FAIL 3: WebSocket upgrade {target_path} -> {line}")
            failures += 1
    else:
        print("SKIP 3: no browser/devtools target id in /json/list")

    print(f"RESULT: proxy reachable {'with' if failures == 0 else 'not'} without credentials")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
