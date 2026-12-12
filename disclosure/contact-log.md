# Disclosure contact log — skyvern SKY-CDP-01

Target: `Skyvern-AI/skyvern` @ `8527dea` (2026-12-12).
Channel: GitHub private vulnerability reporting, per `SECURITY.md`
(<https://github.com/Skyvern-AI/skyvern/security/advisories/new>). No security
email is published in the repository.

| # | Contact | Address | Purpose | Status | Date (UTC) | Reference |
|---|---------|---------|---------|--------|------------|-----------|
| 1 | VulnCheck (CVE request) | VulnCheck portal | CVE assignment request: SKY-CDP-01 | sent | 2026-12-13 | Submission ID `b8d308a8-608a-4bd7-b5e8-510924c5e3a2` |
| 2 | Skyvern GitHub security | `github.com/Skyvern-AI/skyvern/security/advisories/new` | Private advisory: SKY-CDP-01 | not sent | — | Advisory text ready: [`../cve-submission/advisory.md`](../cve-submission/advisory.md) |
| 3 | — | — | Vendor acknowledgement | — | — | — |

## Sent package

Submitted to VulnCheck for CVE assignment on 2026-12-13 — submission ID
`b8d308a8-608a-4bd7-b5e8-510924c5e3a2`. The vendor advisory has **not** been
sent yet; per coordinated disclosure the vendor goes first via GitHub private
reporting ([`../cve-submission/advisory.md`](../cve-submission/advisory.md)).

## Verification status (2026-12-13)

- Real CLI authentication control (`--api-key`, HTTP + WebSocket): **completed**
  — [`../evidence/poc_run_keyed.log`](../evidence/poc_run_keyed.log),
  [`../pocs/keyed_cli_probe.py`](../pocs/keyed_cli_probe.py).
- Real `browser serve` + real Chromium, unauthenticated CDP: **completed** —
  [`../evidence/poc_run_real.log`](../evidence/poc_run_real.log).
- Independent second-machine test: **pending** (client ran on the audit host
  over its LAN address; not a blocker for private disclosure).
- Vendor disclosure via GitHub private advisory: **not sent** (VulnCheck CVE
  request submitted first, 2026-12-13).

## Vendor expectations

- `SECURITY.md` lists GitHub private reporting as the channel. Nothing else is
  published, so no email will be sent.
- No acknowledgement window is defined. Timing goes to the vendor.

## Watch items

- [x] VulnCheck CVE request submitted — ID `b8d308a8-608a-4bd7-b5e8-510924c5e3a2`
- [ ] Submit SKY-CDP-01 to Skyvern privately (GitHub advisory), record the GHSA id here
- [ ] Vendor acknowledgement
- [ ] Fix release — re-read `unified_server.py` and the serve command, update
      this pack
- [ ] Independent second-machine probe (optional; same-host LAN client already
      proves the off-loopback bind)
- [ ] Disclosure timing — defer to the vendor; no fixed-day embargo
