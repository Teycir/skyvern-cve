# VulnCheck web form — field values (SKY-CDP-01)

Source: <https://vulncheck.com/advisories/report>. Values are ready to paste.

## Shared fields

| Field | Value |
|---|---|
| Your name / credit | Teycir |
| Contact email | teycir@users.noreply.github.com |
| GitHub Username | Teycir |
| Reporting on behalf of | No — I discovered this myself |
| Vendor | Skyvern AI |
| Product | skyvern — CLI `browser serve` command (`skyvern/cli/core/unified_server.py` in `Skyvern-AI/skyvern`) |
| Product URL | https://github.com/Skyvern-AI/skyvern |
| Tested versions | `skyvern` 1.0.58 (PyPI), upstream commit `8527dea885499bfc6022639c449423349c804cbe` (2026-12-12) |
| Coordinate disclosure | Yes — VulnCheck handles vendor outreach |
| Already reported to supplier? | No — vendor contact not yet sent; CVE request submitted to VulnCheck first (2026-12-13) |
| Previously requested CVE from MITRE without response | No |
| Already publicly disclosed? | Yes — the report repo is public: https://github.com/Teycir/skyvern-cve (made public 2026-12-13, before vendor contact) |
| Generated with AI? | Yes — LLM assistant used for source analysis, PoC drafting and report writing; reporter executed and verified every PoC against the real CLI and Chromium |
| Validated on production code? | Yes — release 1.0.58 CLI and Chromium 158.0.8127.88, not a mock (module-level check also ran the unmodified `unified_server.py`) |
| Shodan / Fofa query | N/A — self-hosted CLI, no internet-wide fingerprint |
| Plan to publish on/after coordinated date? | Yes — PoC pack already public at https://github.com/Teycir/skyvern-cve |

## Request 1 — SKY-CDP-01

- **VulnCheck submission ID:** `b8d308a8-608a-4bd7-b5e8-510924c5e3a2` (submitted 2026-12-13)
- **Title:** `skyvern browser serve` exposes unauthenticated Chrome CDP control on all network interfaces
- **Severity:** High, CVSS 3.1 8.3 `CVSS:3.1/AV:A/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:L`
- **CWE:** CWE-306 (primary), CWE-1327, CWE-284
- **Affected component:** `skyvern/cli/core/unified_server.py:82` (unconditional `0.0.0.0` bind), `:42` (auth only `if self.config.api_key`), `skyvern/cli/commands/browser.py:1916-1920` (`--api-key` defaults to `None`)
- **Privileges:** none — no credential needed when `--api-key` is not passed; attacker needs network reachability to port 9222 (LAN, Docker network, same VPC)
- **Details:** paste `details-SKY-CDP-01.md`

## Vendor-contact wording

Vendor has not been contacted yet. When the GitHub private advisory is sent,
update this file and `timeline.md` with the advisory ID and UTC timestamp,
then use:

"Reported to the vendor on <UTC timestamp> via GitHub private vulnerability
reporting (advisory <GHSA-or-draft-id>). Timing is flexible and deferred to
the vendor's remediation capacity."

Do not claim an elapsed window — none exists yet.
