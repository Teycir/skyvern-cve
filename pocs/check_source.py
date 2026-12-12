#!/usr/bin/env python3
"""SKY-CDP-01 static check.

Exits 0 only if the checkout still has the properties that make the finding:
the all-interface bind, the optional API key, the CLI wiring that passes it
through, the loopback URL printed to the user, and the open proxy path.

Usage: check_source.py /path/to/skyvern
"""

from __future__ import annotations

import pathlib
import re
import sys

TOTAL = 8


def fail(msg: str) -> None:
    print(f"FAIL  {msg}")


def ok(msg: str) -> None:
    print(f"PASS  {msg}")


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__.strip())
        return 2
    root = pathlib.Path(sys.argv[1])
    server = root / "skyvern/cli/core/unified_server.py"
    cli = root / "skyvern/cli/commands/browser.py"
    for p in (server, cli):
        if not p.is_file():
            fail(f"missing {p}")
            return 1

    s = server.read_text()
    c = cli.read_text()
    failures = 0

    # 1. The bind is a literal 0.0.0.0, not a configurable host.
    if re.search(r'web\.TCPSite\(\s*self\._runner\s*,\s*"0\.0\.0\.0"\s*,', s):
        ok('unified_server.py binds 0.0.0.0 ("0.0.0.0" literal)')
    else:
        fail('unified_server.py no longer binds the "0.0.0.0" literal')
        failures += 1

    # 2. Auth is conditional on a configured key.
    if re.search(r"if self\.config\.api_key\s*:", s):
        ok("auth middleware runs only when a key is configured")
    else:
        fail("auth middleware no longer guarded by self.config.api_key")
        failures += 1

    # 3. The serve command's --api-key defaults to None.
    m = re.search(r"def serve\((.*?)\n\) -> None:", c, re.S)
    if not m:
        fail("could not locate def serve(...) in browser.py")
        return 1
    sig = m.group(1)
    if re.search(r"api_key:\s*str\s*\|\s*None\s*=\s*typer\.Option\(\s*None", sig):
        ok("serve --api-key defaults to None (auth is opt-in)")
    else:
        fail("serve --api-key no longer defaults to None")
        failures += 1

    # 4. No host/bind option on serve.
    if re.search(r"typer\.Option\(", sig) and not re.search(r"host|bind", sig, re.I):
        ok("serve has no --host / --bind option")
    else:
        fail("serve now takes a host/bind option; re-check the finding")
        failures += 1

    # 5. Only --tunnel enforces a key.
    if re.search(r"if tunnel:\s*\n\s*api_key\s*=\s*_require_tunnel_api_key\(", c):
        ok("only --tunnel requires an API key")
    else:
        fail("the tunnel-only key requirement changed")
        failures += 1

    # 6. The printed URL is loopback.
    if re.search(r'"server_url":\s*f"http://127\.0\.0\.1:\{port\}"', c):
        ok("serve prints http://127.0.0.1:{port}")
    else:
        fail("serve no longer prints the loopback URL")
        failures += 1

    # 7. The devtools proxy forwards with no path filter.
    if re.search(r'ws://127\.0\.0\.1:\{self\.config\.chrome_cdp_port\}/devtools/\{path\}', s):
        ok("devtools proxy forwards /devtools/{path} unchanged")
    else:
        fail("devtools proxy path handling changed")
        failures += 1

    # 8. The CLI really hands that optional key to the server it starts.
    if re.search(
        r"UnifiedServerConfig\(\s*\n\s*port=port,\s*\n\s*chrome_cdp_port=chrome_internal_port,\s*\n\s*api_key=api_key,",
        c,
    ):
        ok("serve passes api_key into UnifiedServerConfig (key flows from the flag)")
    else:
        fail("UnifiedServerConfig no longer receives api_key=api_key")
        failures += 1

    print(f"RESULT: {TOTAL - failures}/{TOTAL} checks show SKY-CDP-01")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
