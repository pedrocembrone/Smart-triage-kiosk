# Triage rules

Generic service catalogue and document checklists used by the prototype. They are written from **general, public information** about civil registry services in Brazil and simplified for the demo; they are not the office's internal procedures.

Rules are stored as **data** (one object per service in `prototype/index.html`), so clerks can change a checklist without a code release.

| Service | Typical desk time | Checklist questions (any "No" ends the session with a document list) |
|---|---:|---|
| Certificates (birth, marriage, death copies) | ~7 min | Do you have the full name and date of the record? · Do you have an official photo ID? |
| Notarization (signature recognition) | ~6 min | Is your ID original, with an up-to-date photo? · Is every person who must sign here today? |
| Document authentication (certified copies) | ~4 min | Do you have the original document with you? |
| Marriage application | ~20 min | Are both partners here today? · Do both have birth certificates and IDs? · Are two adult witnesses here with IDs? |
| Birth registration | ~15 min | Do you have the hospital birth record? · Do you have the parents' official IDs? |
| Information & status | 0 (answered at the kiosk) | No checklist: opening hours, fees and a QR code to the status lookup |

## Outcomes

| Outcome | When | What the citizen gets | Logged as |
|---|---|---|---|
| **Deflected: not ready** | Any checklist answer is "No" | Exact missing-document list + QR code with the list and a booking link | `deflected_at_kiosk = true` |
| **Deflected: information** | Information & status chosen | Answer on screen + QR code to the status page | `deflected_at_kiosk = true` |
| **Normal ticket** | All answers "Yes", no priority | `N-###` ticket with estimated wait | `is_priority = false` |
| **Priority ticket** | All answers "Yes" + priority group | `P-###` ticket, called first | `is_priority = true` |

Priority groups shown on screen: adults aged 60 or over, people with disabilities, pregnant or breastfeeding people, and people with a child on their lap, following Brazilian priority-service law.

## Queue model

- Multi-desk queue (4 desks by default), **priority first, then first come, first served**.
- Desk times follow a right-skewed (gamma) distribution around the typical times above.
- Estimated wait on the ticket = simulated start time minus issue time.
