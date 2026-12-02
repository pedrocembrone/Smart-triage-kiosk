# Architecture decisions

Short architecture decision records (ADRs) behind the kiosk design. Context: a high-volume public registry office with a very small in-house IT team, strict data protection rules (LGPD) and national minimum IT security standards for registry offices.

## ADR-1: Web app in kiosk mode, not a native app
- **Decision:** the kiosk runs a responsive web app in the operating system's built-in kiosk mode.
- **Why:** one codebase shared with the office's website; updates are deployed server-side without touching the device; no extra licence.
- **Trade-off:** depends on network availability. Mitigated by the contingency plan (reception keeps working normally if the kiosk is down) and remote monitoring.

## ADR-2: Triage rules as data
- **Decision:** services, checklist questions and missing-document texts live in a data file / API response, not in code.
- **Why:** requirements change with regulation and internal practice; clerks can update them without a release.

## ADR-3: No personal data at triage
- **Decision:** the triage flow never asks for a name, ID number or phone. Sessions are logged as anonymous events: `timestamp`, `service_category`, `is_priority`, `deflected_at_kiosk`.
- **Why:** removes most privacy risk from the most-used flow while still enabling queue analytics.
- **Consequence:** the QR code carries only the generic document list and a booking link, never personal data.

## ADR-4: Kiosk on an isolated network segment
- **Decision:** the kiosk sits on its own VLAN / guest segment and can reach only the public web endpoints it needs.
- **Why:** a public-use device must not be able to reach clerks' workstations; the national IT standard for registry offices requires separating public-use and administrative environments.

## ADR-5: Locked-down hardware
- **Decision:** OS kiosk mode, no physical keyboard, USB ports hidden inside the enclosure, automatic updates, floor anchoring, remote health monitoring.
- **Why:** unattended device in a public lobby.

## ADR-6: Document pre-capture is a separate phase
- **Decision:** capturing ID documents as a PDF for the clerk (phase 2) is scoped separately and gated on a privacy impact assessment.
- **Controls designed:** opt-in after an on-screen privacy notice; overhead document camera with an open tray (the original never goes inside the machine); encryption in transit and at rest; clerk-only access with individual accounts and 2FA; access log; automatic deletion when the service ends or within 24 hours.

## ADR-7: Build vs. buy
- **Analysis:** modular build ~R$ 11.8k CAPEX with no licence vs. commercial turnkey ~R$ 19.0k plus licence (see `feasibility/capex-opex.csv`).
- **Recommendation:** modular build, on total cost of ownership.
- **Decision taken by leadership:** implementation by an approved third-party vendor, trading higher CAPEX for a single support contract given the size of the in-house IT team. The triage flow, rules, network and privacy requirements in this repository formed the handoff.
