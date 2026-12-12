# Disclosure timeline — SKY-CDP-01 (UTC)

| Date (UTC) | Event |
|---|---|
| 2026-12-12 | Full audit of `Skyvern-AI/skyvern` @ `8527dea885499bfc6022639c449423349c804cbe`; `browser serve` finding confirmed in source |
| 2026-12-12 | Private advisory submitted to Skyvern via GitHub API — GHSA `GHSA-6mqg-wvrj-m6jg` (triage) |
| 2026-12-13 | Module-level runtime proof (`unified_server.py` + stand-in Chrome): no-key LAN access, 401 control — `evidence/poc_run.log` |
| 2026-12-13 | Real CLI + real Chromium run: `/json` reads, CDP upgrade, cookie read, navigation — `evidence/poc_run_real.log` |
| 2026-12-13 | Auth control on real CLI: `--api-key` → 401 without/wrong key, 200 correct, WS upgrade rejected — `evidence/poc_run_keyed.log` |
| 2026-12-13 | V3 review corrections applied; report repo made public — https://github.com/Teycir/skyvern-cve |
| 2026-12-13 | CVE assignment requested from VulnCheck — submission `b8d308a8-608a-4bd7-b5e8-510924c5e3a2` |
| 2026-12-13 | GHSA `GHSA-6mqg-wvrj-m6jg`: severity set to `high` via API after GitHub flagged "required information missing"; CVSS/CWE remain in the description body (reporter API cannot set structured fields) |
| — | Vendor acknowledgement — pending |
| — | CVE ID issued — pending |

Timing is flexible and deferred to the vendor/CNA. No fixed-day embargo is
proposed.
