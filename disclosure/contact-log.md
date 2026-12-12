# Disclosure contact log — skyvern SKY-CDP-01

Target: `Skyvern-AI/skyvern` @ `8527dea` (2026-12-12).
Channel: GitHub private vulnerability reporting, per `SECURITY.md`
(<https://github.com/Skyvern-AI/skyvern/security/advisories/new>). No security
email is published in the repository.

| # | Contact | Address | Purpose | Status | Date (UTC) | Reference |
|---|---------|---------|---------|--------|------------|-----------|
| 1 | Skyvern GitHub security | `github.com/Skyvern-AI/skyvern/security/advisories/new` | Private advisory: SKY-CDP-01 | not sent | — | Advisory text ready: [`../cve-submission/advisory.md`](../cve-submission/advisory.md) |
| 2 | — | — | Vendor acknowledgement | — | — | — |

## Sent package

Nothing sent yet — vendor disclosure is pending. The package to send is this
repository plus [`../cve-submission/report.md`](../cve-submission/report.md).

## Verification status (2026-12-13)

- Real CLI authentication control (`--api-key`, HTTP + WebSocket): **completed**
  — [`../evidence/poc_run_keyed.log`](../evidence/poc_run_keyed.log),
  [`../pocs/keyed_cli_probe.py`](../pocs/keyed_cli_probe.py).
- Real `browser serve` + real Chromium, unauthenticated CDP: **completed** —
  [`../evidence/poc_run_real.log`](../evidence/poc_run_real.log).
- Independent second-machine test: **pending** (client ran on the audit host
  over its LAN address; not a blocker for private disclosure).
- Vendor disclosure: **not sent**.

## Vendor expectations

- `SECURITY.md` lists GitHub private reporting as the channel. Nothing else is
  published, so no email will be sent.
- No acknowledgement window is defined. Timing goes to the vendor.

## Watch items

- [ ] Submit SKY-CDP-01 privately, record the GHSA id here
- [ ] Vendor acknowledgement
- [ ] Fix release — re-read `unified_server.py` and the serve command, update
      this pack
- [ ] Independent second-machine probe (optional; same-host LAN client already
      proves the off-loopback bind)
- [ ] Disclosure timing — defer to the vendor; no fixed-day embargo
