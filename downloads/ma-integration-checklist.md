# M&A technical integration checklist

Plan IT and technical integration from diligence through Day 1 and Day 100, so the deal thesis survives contact with the systems.

- Source: https://summervillelabs.com/frameworks/ma-integration-checklist
- License: Free to use and adapt under CC BY 4.0. Please keep this credit: Summerville Labs, summervillelabs.com. License deed: https://creativecommons.org/licenses/by/4.0/
- When to use: From the first diligence request through the Day 100 review.
- Who is in the room: Integration lead, IT and security leads from both companies, the data owner, legal, and procurement.
- Format: 22 checks across three phases.

## How to use this with Claude or another AI assistant

Attach this file, then send the prompt below with the brackets filled in.

> Use the attached checklist to build an integration readiness view for this deal: [describe both companies, the deal thesis, systems you know about, and the target close date]. Group the items by phase, mark what is unknown, and draft the Day 1 blocker list with owners by role. Flag any item where the deal thesis and the technical reality look like they conflict.

## How to use it

1. Start at diligence. Most Day 1 surprises are diligence gaps.
2. Treat each phase as a gate. Close the phase's Blockers before moving on, or price the gap into the deal.
3. Do not connect networks until TE1 passes.
4. At Day 100, decide what is done, what carries forward, and what is retired.

## Phases

- **Diligence**: before signing
- **Day 1**: at close
- **Day 100**

## The checks

### Value

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| VA1 | The deal thesis is translated into integration outcomes with acceptance criteria | Integration charter stating what must be true at Day 1 and at Day 100 | Integration lead | Blocker | Diligence | | |
| VA2 | Every system has a keep, migrate, or retire decision tied to the thesis | Application disposition list with owners and dates | Integration lead | Blocker | Day 100 | | |

### People

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| PE1 | Key technical people are identified, with a retention and knowledge-transfer plan | Key-person list, risk rating, and transfer schedule | Integration lead with HR | Blocker | Diligence | | |
| PE2 | Every incoming employee can work on Day 1: identity, email, devices, and building access | Day 1 access test with a pilot group | IT lead | Blocker | Day 1 | | |
| PE3 | Both IT teams know who decides what during integration | Decision rights (RACI) and an integration governance cadence | Integration lead | Blocker | Day 1 | | |
| PE4 | Customers and partners know what changes for them, and when | Customer communication plan and support scripts | Comms owner | Blocker | Day 1 | | |
| PE5 | Integration staffing is protected from day-to-day operations work | Named integration team with time allocations agreed by both leaders | Integration lead | Advisory | Day 1 | | |

### Process

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| PR1 | Transition services are scoped, with exit dates and owners | TSA schedule with an exit plan for each service | Integration lead | Blocker | Diligence | | |
| PR2 | Change freezes are agreed for both environments around close | Freeze calendar and an exception path | IT lead | Blocker | Day 1 | | |
| PR3 | Integration work runs on one plan with a weekly risk review | Integrated plan, RAID log, and status cadence | Integration lead | Blocker | Day 1 | | |
| PR4 | The acquired company's controls are mapped to the parent's control set, with gaps scheduled | Control gap list with remediation dates | Compliance owner | Blocker | Day 100 | | |

### Data

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| DA1 | You know where customer, employee, and financial data lives, and how sensitive it is | Data inventory with classification | Data owner | Blocker | Diligence | | |
| DA2 | Contractual and legal limits on moving data are known | Notes on customer contracts, data residency, legal holds, and consent terms | Legal with the data owner | Blocker | Diligence | | |
| DA3 | Migrations are reconciled before any source system is shut down | Counts, totals, and sample checks signed off | Data owner | Blocker | Day 100 | | |
| DA4 | Retention and deletion obligations carry over to migrated data | Retention schedule applied to migrated data | Data owner | Advisory | Day 100 | | |

### Architecture

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| AR1 | Network connectivity between the companies is designed and security reviewed | Interconnect design and approved firewall rules | Network lead | Blocker | Day 1 | | |
| AR2 | Identity is federated or migrated, with a path for every application | SSO and directory plan per application | IT lead | Blocker | Day 1 | | |
| AR3 | Integration points between products are mapped with owners | Interface inventory and target architecture | Architecture lead | Advisory | Day 100 | | |

### Technology

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| TE1 | The acquired environment's security posture is assessed before any connection | Vulnerability scan, endpoint coverage, and open findings | Security lead | Blocker | Diligence | | |
| TE2 | Software licenses and vendor contracts are reviewed for assignment and change-of-control terms | Contract review list with renewal dates | Procurement with legal | Blocker | Diligence | | |
| TE3 | Endpoints are enrolled in device management and protection | Enrollment report | IT lead | Blocker | Day 100 | | |
| TE4 | Overlapping tools are rationalized, with migration dates | Tool overlap list with a decision for each | IT lead | Advisory | Day 100 | | |

## Decision rule

- **Diligence gate:** do not sign with open Diligence Blockers unless the price or terms account for them.
- **Day 1 gate:** every Day 1 Blocker has evidence, and TE1 passed before any network connection.
- **Day 100 gate:** every remaining item is done, carried forward with an owner and date, or retired on purpose.

## Where this comes from

Built from hands-on technical integration and IT due diligence work across acquisitions in fintech and technology companies.
