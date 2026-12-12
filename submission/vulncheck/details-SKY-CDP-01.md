# SKY-CDP-01 — `skyvern browser serve` exposes unauthenticated Chrome CDP on all interfaces

**Severity:** High — CVSS:3.1 8.3 `CVSS:3.1/AV:A/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:L`
(CVSS calculator: https://www.first.org/cvss/calculator/3.1)
**CWE:** CWE-306 (missing authentication for a critical function), CWE-1327
(binding to an unintended address), CWE-284 (improper access control)

## Summary

`skyvern browser serve` starts an HTTP/WebSocket proxy in front of a Chrome
DevTools Protocol (CDP) endpoint. The proxy binds unconditionally to
`0.0.0.0` on port 9222 (`skyvern/cli/core/unified_server.py:82`) and checks an
`x-api-key` credential only when the user passed `--api-key`
(`unified_server.py:42`). Plain `skyvern browser serve`, which the CLI help
presents as a local command, starts with no key and then prints
`http://127.0.0.1:9222` (`commands/browser.py:2107`), so the user believes
only localhost can connect.

Any host that can reach port 9222 — a LAN peer, a Docker network neighbour, a
VM in the same VPC — gets full CDP control of the served Chrome: read cookies
and storage, execute JavaScript, navigate pages, and download files. That is
session compromise and actions as every signed-in account in the profile.

## Affected code (skyvern @ 8527dea885499bfc6022639c449423349c804cbe)

- `skyvern/cli/commands/browser.py:1894` — registers `serve`.
- `skyvern/cli/commands/browser.py:1916-1920` — `--api-key` defaults to
  `typer.Option(None, ...)`.
- `skyvern/cli/commands/browser.py:1980-1981` — only `--tunnel` calls
  `_require_tunnel_api_key`.
- `skyvern/cli/commands/browser.py:2093-2098` — passes `api_key` into
  `UnifiedServerConfig`, so the CLI decides whether auth exists.
- `skyvern/cli/core/unified_server.py:82` —
  `web.TCPSite(self._runner, "0.0.0.0", self.config.port)`, unconditional; no
  `--host` option exists.
- `skyvern/cli/core/unified_server.py:42` — auth only `if self.config.api_key:`.
- `skyvern/cli/core/unified_server.py:75-86` — `/json`, `/json/version`,
  `/json/list`, `/json/protocol`, `/devtools/{path:.*}`, `/health`.
- `skyvern/cli/core/unified_server.py:158-196` — `/devtools/{path:.*}` proxies
  to `ws://127.0.0.1:{chrome_cdp_port}/devtools/{path}` with no path filter.
- `docs/browsers.mdx:419` — the exposure warning covers the ngrok tunnel only.

Chrome itself is not the exposure: it keeps CDP on loopback. The proxy
publishes it.

## Reproduction

Victim machine:

```bash
skyvern browser serve            # no --api-key; default port 9222
# prints server_url http://127.0.0.1:9222
```

Any host that can reach port 9222:

```bash
curl -s http://victim:9222/json/list                    # target list, no credential
websocat ws://victim:9222/devtools/browser/<id>
{"id":1,"method":"Storage.getCookies"}
{"id":2,"method":"Network.getAllCookies"}
{"id":3,"method":"Page.navigate","params":{"url":"https://example.com"}}
{"id":4,"method":"Runtime.evaluate","params":{"expression":"document.title"}}
```

## Authentication control

With `skyvern browser serve --api-key <key>` on the real CLI (skyvern 1.0.58,
Chromium 158.0.8127.88): HTTP returns 401 without a key and with a wrong key,
200 with the correct key; the WebSocket upgrade is rejected with HTTP 401
without the key and answers CDP (101) with it. The authentication mechanism
exists — the default configuration simply does not enable it while binding
every interface.

## Impact

- Read of every cookie and storage entry in the served Chrome profile:
  potential session compromise of websites whose authentication material is
  accessible through that browser context.
- JavaScript execution in the browser context and navigation as the user.
- File download to the host through CDP.

`A:L` rather than `A:H`: full browser control is demonstrated, but loss of
availability of the Skyvern service itself is not; `Browser.close` ends the
Chrome session while the CLI and proxy keep running.

Precondition: the command runs and the attacker can reach the port. The
`0.0.0.0` bind makes that "same network", not "same machine".

## Tested versions

- `skyvern` 1.0.58 (PyPI), commit `8527dea885499bfc6022639c449423349c804cbe`
- Chromium 158.0.8127.88, Linux 6.14.0-37-generic x86_64
- Module-level check: unmodified `unified_server.py` from the pinned commit
  with a stand-in Chrome

Caveat: the probe client ran on the same host over its LAN address — this
proves the proxy accepts off-loopback connections but is not yet an
independent second-machine test.

## Proof of concept and evidence

Public report repo: https://github.com/Teycir/skyvern-cve

- `pocs/real_cli_probe.py` — drives the real `browser serve`: `/json` reads,
  WebSocket upgrade, cookie set/read, `Page.navigate`
  (`evidence/poc_run_real.log`)
- `pocs/keyed_cli_probe.py` — auth control against `--api-key`
  (`evidence/poc_run_keyed.log`)
- `pocs/reproduce_all.sh` — one-command static checks + module-level runtime
  proof
- `cve-submission/report.md` — full report with line-referenced source

## Suggested fix

1. Bind `127.0.0.1` by default; add `--host` for container use and never pick
   `0.0.0.0` on the user's behalf.
2. When the bind is not loopback, require `--api-key` and refuse to start
   without it (as `--tunnel` already does).
3. Print the address actually bound and warn when it is not loopback.
4. Check `Host` against the bound address and refuse a foreign `Origin` or
   `Sec-Fetch-Site: cross-site` on HTTP routes and the WebSocket upgrade.
5. Consider a per-run random path prefix or token for `/devtools/*`.

## Disclosure status

Reported to VulnCheck for CVE assignment on 2026-12-13 (submission
`b8d308a8-608a-4bd7-b5e8-510924c5e3a2`). Vendor contact via GitHub private
vulnerability reporting is pending; timing is flexible and deferred to the
vendor.

AI involvement: LLM assistant used for source analysis, PoC drafting and
report writing; the reporter executed and verified every PoC against the real
CLI and Chromium.
