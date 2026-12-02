# Self-Service Triage Kiosk for a High-Volume Public Registry Office

**Product discovery, solution architecture and CAPEX/OPEX feasibility for a reception triage kiosk, from bottleneck diagnosis to an approved business case handed off to a third-party vendor.**

![Status](https://img.shields.io/badge/status-approved%20%E2%86%92%20vendor%20implementation-1f6f43)
![Role](https://img.shields.io/badge/role-product%20%2B%20solution%20architecture-13242e)
![Stack](https://img.shields.io/badge/prototype-HTML%20%7C%20CSS%20%7C%20Vanilla%20JS-d6127e)
![Analytics](https://img.shields.io/badge/analytics-Python%20%7C%20pandas%20%7C%20numpy-a8551b)

> **Confidentiality note.** This case study comes from my Computer Science internship at a public registry and civil documentation office in Brazil. The office, its staff, its internal systems and its real operational figures are not disclosed. All data in this repository is **synthetic**, and every financial figure is a **market reference or an estimate** collected during the feasibility study.

---

## Table of contents

1. [Executive summary](#1-executive-summary)
2. [Business problem](#2-business-problem)
3. [System architecture and user triage flow](#3-system-architecture-and-user-triage-flow)
4. [Hardware and financial feasibility study](#4-hardware-and-financial-feasibility-study)
5. [Compliance by design](#5-compliance-by-design)
6. [Outcome and production rollout](#6-outcome-and-production-rollout)
7. [Repository structure](#7-repository-structure)
8. [Running the prototype and the analytics](#8-running-the-prototype-and-the-analytics)
9. [What I would do next](#9-what-i-would-do-next)

---

## 1. Executive summary

| | |
|---|---|
| **Context** | High-volume public registry and civil documentation office: certificates, notarization, document authentication, marriage applications and birth registration. |
| **Problem** | Simple triage questions ("Which documents do I need?", "Is my paperwork complete?") were being answered at the main service desks, after citizens had already waited in line. |
| **Solution** | A compact, touch-first triage kiosk at the entrance. It checks document requirements *before* the queue, issues normal or priority tickets, and sends citizens who are not ready home with an exact document list and a booking link (QR code). |
| **My role** | Mapped the reception flow, designed the triage logic and system architecture, ran the hardware and CAPEX/OPEX feasibility study, built the business case and a working prototype. |
| **Decision** | Leadership approved the business case and assigned production implementation to a third-party vendor. |
| **Recommended build** | Modular build: ~R$ 11.8k (~US$ 2.3k) CAPEX vs. ~R$ 19.0k (~US$ 3.7k) plus licensing for a commercial turnkey kiosk. |

| Kiosk triage UI | Live queue & BI dashboard |
|---|---|
| ![Kiosk UI](docs/img/kiosk-ui.png) | ![Dashboard](docs/img/dashboard.png) |

---

## 2. Business problem

Reception was the bottleneck, not the service desks themselves.

- **Wasted desk time.** Citizens without the right paperwork waited in line only to learn at the desk that a document was missing. Every one of those visits used a skilled clerk's time and ended with a return trip.
- **Information-only visits.** Questions about requirements, opening hours or request status went through the same queue as complex legal acts.
- **Accessibility gap.** The office serves elderly citizens, people with low literacy and people with disabilities. A text-heavy self-service screen would have excluded exactly the people who need help most.
- **No data.** Without a record of *why* people came in, nobody could size the problem or prove an improvement.

**Design goals that came from this diagnosis**

| Goal | Target |
|---|---|
| Fast triage | 4 taps or fewer, about 60 to 90 seconds per session |
| Understandable by everyone | Icons, colour, audio narration, sign-language videos and large-text mode; usable without reading |
| Zero personal data at triage | The checklist collects no personal data |
| Measurable | Every session is logged anonymously for queue and deflection analytics |

---

## 3. System architecture and user triage flow

### 3.1 User triage flow

```mermaid
flowchart TD
    A([Citizen arrives]) --> B[Touch to start<br/>audio + large icons]
    B --> C{Choose service}
    C -->|Information / status| D[Answer shown on screen<br/>+ QR to status page]
    D --> X([Resolved at kiosk<br/>DEFLECTED])
    C -->|Certificates, notarization,<br/>authentication, marriage, birth| E[Document checklist<br/>2-3 yes/no questions]
    E --> F{All requirements met?}
    F -->|No| G[Exact missing-document list<br/>+ QR with booking link]
    G --> X
    F -->|Yes| H{Priority service?<br/>60+, disability, pregnancy, infant}
    H -->|Yes| I[Priority ticket P-###]
    H -->|No| J[Normal ticket N-###]
    I --> K[Estimated wait shown<br/>ticket printed]
    J --> K
    K --> L([Service desk])
    X -. anonymous event .-> M[(Session log)]
    K -. anonymous event .-> M
    M --> N[Queue and BI dashboard]
```

### 3.2 Solution architecture

```mermaid
flowchart LR
    subgraph Kiosk["Kiosk (isolated public network)"]
        UI[Triage web app<br/>kiosk mode, touch UI]
        PR[Thermal printer]
        CAM[Document camera<br/>optional phase 2]
    end
    subgraph Server["Existing web server (HTTPS)"]
        API[Triage API<br/>services + rules]
        LOG[(Anonymous session log)]
        QR[Dynamic QR generator<br/>document list + booking link]
    end
    subgraph Office["Internal network"]
        DESK[Clerk panel<br/>individual accounts + 2FA]
        BI[Queue and BI dashboard]
    end
    PHONE[Citizen phone]

    UI -->|service rules| API
    UI --> PR
    API --> LOG
    API --> QR
    QR -->|scan| PHONE
    LOG --> BI
    API -->|tickets| DESK
```

**Key architecture decisions**

| Decision | Why |
|---|---|
| Web app in kiosk mode, not a native app | Same codebase as the office's website; updates without touching the device; locked down with the OS's built-in kiosk mode. |
| Requirement rules stored as data, not code | Clerks can update checklists without a release. |
| Kiosk on an isolated network segment | A public-use device must never reach clerks' workstations, as Brazilian registry IT standards require. |
| No personal data at triage | Removes most privacy risk from the most-used flow; anonymous events still power the analytics. |
| QR handoff to the citizen's phone | The citizen leaves with the exact list and a booking link; nothing is printed or stored about them. |

---

## 4. Hardware and financial feasibility study

Prices are Brazilian market references from December 2026 and estimates. USD figures use an illustrative rate of **R$ 5.10 = US$ 1** for readability only.

### 4.1 CAPEX: modular build vs. commercial turnkey kiosk

| Item | Modular build (R$) | Commercial turnkey (R$) | Notes |
|---|---:|---:|---|
| Floor stand with document tray (custom steel, anti-theft) | 2,000 | incl. | Estimate; 3 quotes required |
| 15" capacitive touchscreen | 1,800 | incl. | Market reference |
| Mini-PC, Windows 11 Pro (built-in kiosk mode) | 2,200 | incl. | Estimate |
| 80 mm thermal ticket printer | 1,023 | incl. | Market reference |
| Document camera, 8 MP (phase 2: document pre-capture) | 1,127 | incl. | Market reference |
| Cables, surge protection, accessories | 280 | incl. | Estimate |
| Turnkey kiosk (PC + touch + printer + scanner) | n/a | 15,000 | Estimate; no public price |
| Isolated network for the kiosk | 400 | 400 | Estimate |
| Installation, floor anchoring | 200 | 200 | Estimate |
| Signage and privacy notice | 480 | 480 | Estimate |
| Accessibility: recorded narration and sign-language videos | 1,200 | 1,200 | Estimate |
| **Subtotal** | **10,710** | **17,280** | |
| Contingency (10%) | 1,071 | 1,728 | |
| **Total CAPEX** | **11,781 (~US$ 2,310)** | **19,008 (~US$ 3,727)** | Turnkey excludes software licence |

### 4.2 OPEX (annual, estimated)

| Item | Modular build | Commercial turnkey |
|---|---|---|
| Software licence | R$ 0 (in-house web app) | Vendor quote (usually monthly) |
| Thermal paper | ~R$ 780 (about 1 roll per week) | Same |
| Hardware warranty and support | Per-part warranty (12 months typical) | Single vendor warranty and support contract |
| Maintenance effort | Internal IT team | Vendor |

### 4.3 ROI model: staff hours saved (illustrative)

The office's real volumes are confidential, so the model is published with **explicit assumptions**. A pilot replaces them with measured values.

| Assumption | Value |
|---|---:|
| Visitors per day | 250 |
| Share arriving with incomplete documents | 15% |
| Share of those caught at the kiosk | 60% |
| Desk minutes spent on an unproductive visit | 6 |
| Working days per month | 21 |

```
Staff minutes saved per day = 250 × 0.15 × 0.60 × 6 = 135 min ≈ 2.25 h
Staff hours saved per month = 2.25 × 21 ≈ 47 h   (≈ 567 h per year)
```

With an example fully loaded staff cost of R$ 35/hour, that is about **R$ 1,654/month** of desk capacity freed:

| | Modular build | Commercial turnkey |
|---|---:|---:|
| CAPEX | R$ 11,781 | R$ 19,008 + licence |
| Payback on freed desk capacity | **~7 months** | ~11.5 months, before licence fees |

The value is mostly **capacity**, not cash: the hours go back to the service desks as shorter lines and fewer return visits. The `analytics/` folder runs the same logic on a synthetic 30-day dataset.

### 4.4 Recommendation in the business case

The **modular build** was recommended on total cost of ownership: about 38% cheaper, no licence fees, and full control of the triage rules and integrations. The commercial kiosk's main advantage is a **single support contract**, which matters a lot when the in-house IT team is very small.

---

## 5. Compliance by design

Brazil's data protection law (LGPD) applies to registry offices under the same rules as public bodies, and national registry IT standards set minimum security controls. The design handles both from the start:

- **Triage collects no personal data.** Sessions are logged as anonymous events: service, timestamp, outcome, priority flag.
- **Network segmentation.** The kiosk sits on its own segment and never reaches internal workstations.
- **Locked-down device.** OS kiosk mode, no keyboard or exposed USB ports, automatic updates, remote monitoring, floor anchoring.
- **Accessibility.** WCAG 2.2 AA as the interface target, audio narration, sign-language videos, high contrast, large text and a physical layout following Brazil's accessibility standard (ABNT NBR 9050).
- **Phase 2 (document pre-capture)** was scoped with a privacy impact assessment, an on-screen privacy notice, encryption in transit and at rest, clerk-only access with 2FA, and automatic deletion within 24 hours.

*This section describes design decisions. It is not legal advice.*

---

## 6. Outcome and production rollout

- **Business case approved.** Leadership approved the triage kiosk based on the flow mapping, the architecture and the CAPEX/OPEX study.
- **Vendor implementation.** Production implementation was assigned to an approved third-party vendor. That trade-off was set out in the business case: higher CAPEX in exchange for a single support contract, given the size of the in-house IT team.
- **My handoff to the vendor:** the triage flow and service rules, the architecture and network requirements, the security and privacy requirements, and the KPIs the rollout should be measured against.

**What this project demonstrates**

| Skill | Evidence |
|---|---|
| Product ownership | Diagnosed the real bottleneck, defined goals and KPIs, and turned them into an approved scope |
| Solution architecture | Kiosk-to-server architecture, network isolation, privacy by design, vendor-ready requirements |
| Hardware feasibility | Bill of materials, modular vs. turnkey trade-offs, TCO thinking (technical background in mechatronics) |
| Data analytics | Queue KPIs, deflection model, synthetic dataset and analysis in Python |
| Prototyping | Working kiosk UI and live queue dashboard in plain HTML/CSS/JS |

> **Results disclosure:** at the time of writing, the system is in vendor implementation. No production metrics are claimed. The figures above are projections from an explicit model.

### KPIs defined for the rollout

| KPI | Definition | Pilot target |
|---|---|---|
| Kiosk adoption | Kiosk sessions ÷ visitors | ≥ 40% |
| Average triage time | Session start to ticket or deflection | ≤ 90 s |
| Deflection rate | Sessions resolved at the kiosk ÷ all sessions | Tracked; baseline in the first month |
| Unproductive desk visits | Desk visits ending in "missing document" | −30% vs. baseline |
| Average wait time (AWT) | Ticket issued to called at a desk | Below the pre-kiosk baseline |

---

## 7. Repository structure

```
smart-triage-kiosk/
├── README.md                      # This case study
├── LICENSE                        # MIT
├── prototype/
│   └── index.html                 # Kiosk UI + live queue & BI dashboard (single file, no build step)
├── analytics/
│   ├── queue_simulation.py        # Synthetic 30-day kiosk log + operational KPIs
│   ├── requirements.txt           # pandas, numpy
│   └── output/                    # Generated CSV and KPI summary (git-ignored)
├── docs/
│   ├── architecture.md            # Architecture decisions in detail
│   ├── triage-rules.md            # Services and document checklists (generic, public information)
│   ├── feasibility/
│   │   └── capex-opex.csv         # Bill of materials and cost comparison
│   └── img/
│       ├── kiosk-ui.png           # Screenshot of the prototype
│       └── dashboard.png
└── .gitignore
```

---

## 8. Running the prototype and the analytics

**Prototype:** no install needed.

```bash
git clone https://github.com/pedrocembrone/smart-triage-kiosk.git
cd smart-triage-kiosk/prototype
open index.html        # or double-click it; any modern browser works
```

- **Kiosk tab:** go through a triage session. Not-ready sessions end with a document list and a QR code. Ready sessions print a normal or priority ticket.
- **Live queue tab:** every kiosk session updates the KPIs. **Simulate rush hour** adds a burst of synthetic traffic.

**Analytics:**

```bash
cd analytics
pip install -r requirements.txt
python queue_simulation.py              # 30 calendar days, 4 desks, seed 42
python queue_simulation.py --desks 3    # what-if: one desk fewer
```

It writes `output/kiosk_triage_logs.csv` (`timestamp`, `service_category`, `is_priority`, `deflected_at_kiosk`, `wait_time_sec`, `service_duration_sec`), runs a priority-first multi-desk queue simulation and prints the KPIs. Sample output (synthetic data, seed 42):

```
Business days analysed        22
Kiosk sessions                5,608 (255/day)
Deflection rate               24.1%  (resolved at the kiosk)
Average wait time (AWT)       3.4 min   p90 10.9 min
  priority / normal           0.9 / 4.1 min
Peak hour                     10:00 (34 sessions/day avg)
Staff hours freed per month   48 h
```

The what-if run shows why staffing matters: with 3 desks instead of 4, the AWT rises from about 3 to about 19 minutes on the same demand.

---

## 9. What I would do next

- Run a 30-day pilot with one or two high-volume services and replace the ROI assumptions with measured data.
- A/B test the checklist wording for first-time and low-literacy users.
- Feed kiosk deflection data into staffing: open more desks before predicted peaks.
- Phase 2: document pre-capture, gated on the privacy impact assessment.

---

*Built by Pedro Henrique Cembrone de Sá: Computer Science student, technical background in mechatronics, working in data analytics.* [LinkedIn](https://www.linkedin.com/in/<your-profile>)
