#!/usr/bin/env python3
"""SKY-CDP-01 auth control, against the real CLI.

Start the victim with a key:

    skyvern browser serve --api-key test-secret

Then check that the key is the boundary on the real proxy, including on the
WebSocket upgrade:

  1. GET /json/list, no key        -> 401
  2. GET /json/list, wrong key     -> 401
  3. GET /json/list, correct key   -> 200
  4. WebSocket upgrade, no key     -> refused (not 101)
  5. WebSocket upgrade, right key  -> 101, and a CDP call answers
  6. WebSocket upgrade, wrong key  -> refused

Exits 0 only if all six hold.

Usage: keyed_cli_probe.py <host> <port> <api-key>
"""

from __future__ import annotations

import base64
import json
import os
import socket
import sys
import urllib.error
import urllib.request

import aiohttp


def http_status(url: str, key: str | None) -> int:
    req = urllib.request.Request(url, headers={"x-api-key": key} if key else {})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:  # noqa: S310 - probe target is given by the user
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:  # noqa: BLE001
        return 0


def ws_status(host: str, port: int, path: str, key: str | None) -> str:
    """Raw handshake, so a rejected upgrade is visible as a status line."""
    key_b64 = base64.b64encode(os.urandom(16)).decode()
    lines = [
        f"GET {path} HTTP/1.1",
        f"Host: {host}:{port}",
        "Upgrade: websocket",
        "Connection: Upgrade",
        f"Sec-WebSocket-Key: {key_b64}",
        "Sec-WebSocket-Version: 13",
    ]
    if key:
        lines.append(f"x-api-key: {key}")
    req = "\r\n".join(lines) + "\r\n\r\n"
    try:
        with socket.create_connection((host, port), timeout=5) as s:
            s.sendall(req.encode())
            head = s.recv(2048).decode("latin-1", "replace")
    except Exception as e:  # noqa: BLE001
        return f"error {e}"
    return head.splitlines()[0] if head else "empty response"


async def cdp_call(host: str, port: int, key: str) -> str:
    async with aiohttp.ClientSession(headers={"x-api-key": key}) as session:
        async with session.get(f"http://{host}:{port}/json/list") as r:
            targets = await r.json(content_type=None)
        page = next((t for t in targets if t.get("type") == "page"), targets[0])
        ws_url = page["webSocketDebuggerUrl"]
        async with session.ws_connect(ws_url) as ws:
            await ws.send_str(json.dumps({"id": 1, "method": "Browser.getVersion"}))
            while True:
                msg = await ws.receive(timeout=5)
                if msg.type == aiohttp.WSMsgType.TEXT:
                    data = json.loads(msg.data)
                    if data.get("id") == 1:
                        return data.get("result", {}).get("product", "unknown")


async def main() -> int:
    if len(sys.argv) != 4:
        print(__doc__.strip())
        return 2
    host, port, key = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    base = f"http://{host}:{port}"
    failures = 0

    code = http_status(f"{base}/json/list", None)
    print(("PASS 1: /json/list, no key -> 401" if code == 401 else f"FAIL 1: no key -> {code} (want 401)"))
    failures += 0 if code == 401 else 1

    code = http_status(f"{base}/json/list", key + "-wrong")
    print(("PASS 2: /json/list, wrong key -> 401" if code == 401 else f"FAIL 2: wrong key -> {code} (want 401)"))
    failures += 0 if code == 401 else 1

    code = http_status(f"{base}/json/list", key)
    print(("PASS 3: /json/list, correct key -> 200" if code == 200 else f"FAIL 3: correct key -> {code} (want 200)"))
    failures += 0 if code == 200 else 1

    target_path = None
    req = urllib.request.Request(f"{base}/json/list", headers={"x-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:  # noqa: S310
            targets = json.loads(r.read().decode())
        page = next((t for t in targets if t.get("type") == "page"), targets[0])
        url = page.get("webSocketDebuggerUrl", "")
        if "/devtools/" in url:
            target_path = url[url.index("/devtools/") :]
    except Exception as e:  # noqa: BLE001
        print(f"FAIL: cannot read a target with the key: {e}")

    if target_path:
        line = ws_status(host, port, target_path, None)
        ok = " 101 " not in line
        print(("PASS 4: WebSocket, no key -> refused" if ok else f"FAIL 4: no key upgraded: {line}"))
        failures += 0 if ok else 1

        line = ws_status(host, port, target_path, key + "-wrong")
        ok = " 101 " not in line
        print(("PASS 5: WebSocket, wrong key -> refused" if ok else f"FAIL 5: wrong key upgraded: {line}"))
        failures += 0 if ok else 1

        line = ws_status(host, port, target_path, key)
        if " 101 " in line:
            try:
                product = await cdp_call(host, port, key)
                print(f"PASS 6: WebSocket with the key -> 101 and CDP answers ({product})")
            except Exception as e:  # noqa: BLE001
                print(f"FAIL 6: upgraded but CDP failed: {e}")
                failures += 1
        else:
            print(f"FAIL 6: correct key rejected: {line}")
            failures += 1
    else:
        print("FAIL: no target path for the WebSocket checks")
        failures += 1

    print(f"RESULT: {failures} failure(s)")
    if failures == 0:
        print("AUTH CONTROL: the real CLI --api-key protects both HTTP and the WebSocket upgrade")
        return 0
    return 1


if __name__ == "__main__":
    import asyncio

    raise SystemExit(asyncio.run(main()))
