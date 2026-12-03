# The launch gate checklist

Decide go or no-go before any release, migration, or automation goes live, on evidence instead of confidence.

- Source: https://summervillelabs.com/launch-gate-checklist
- License: Free to use and adapt under CC BY 4.0. Please keep this credit: Summerville Labs, summervillelabs.com. License deed: https://creativecommons.org/licenses/by/4.0/
- Aligned with: AWS AI Business Strategist domains: Governance and responsible AI · Readiness and transformation
- When to use: Before anything ships that users, customers, data, or money depend on.
- Who is in the room: Business owner, launch owner, the builder, a reviewer who is not the builder, and the support lead. For Tier 3, add security, compliance, and the data owner.
- Format: 34 core checks plus 9 for AI and automation, sized by tier.

## How to use this with Claude or another AI assistant

Attach this file, then send the prompt below with the brackets filled in.

> Run a launch gate review using the attached checklist. Here is what we are launching: [describe the change, who it affects, and what data it touches]. Decide the tier and say why. For every item at or below that tier, mark PASS only where I have given evidence; otherwise mark UNKNOWN. Unknown counts as not passed. Then give me: the blockers, the advisories with a suggested owner role, your call (GO, GO WITH CONDITIONS, or NO-GO), and the specific evidence I need to clear each blocker. Do not assume evidence I have not given you.

## How to use it

1. Pick the tier. Use the highest tier that any one condition triggers.
2. Work through every item at or below your tier. Skip the rest.
3. For each item, link the evidence. A checked box is a claim; the evidence is what makes it true.
4. Apply the decision rule and record the call.
5. Book the post-launch review before you launch.

## Tiers

- **Tier 1 · Contained**: internal, reversible in minutes, no sensitive data.
- **Tier 2 · Customer-facing**: users or customers see it, or it writes business data.
- **Tier 3 · High stakes**: regulated or sensitive data (payments, financial, health, export-controlled), money movement, an irreversible migration, or many teams or customers at once.

## The checks

### Value

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| VA1 | Outcome and acceptance criteria are written and agreed before build | A short brief with measurable acceptance criteria, approved | Business owner | Blocker | T1 | | |
| VA2 | Scope is signed off by the people who own the outcome | Named approvers and a date on the scope | Business owner | Blocker | T1 | | |
| VA3 | Success and stop thresholds are set in advance | The metric that proves it worked, the result that triggers rollback or retirement, and a review date (see the value and kill criteria worksheet) | Business owner | Blocker | T2 | | |

### People

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| PE1 | A named launch owner is reachable for the whole launch window, with a deputy who can make the call | Names and contact paths in the runbook | Launch owner | Blocker | T1 | | |
| PE2 | Support knows it is coming and can handle the first questions | Walkthrough held; known issues and the escalation path published where support works | Support lead | Blocker | T2 | | |
| PE3 | Responders have the access they need now, not on request during an incident | Each responder has tested their production access | Operations lead | Blocker | T2 | | |
| PE4 | Stakeholders, users, and customers know what is changing and when | Comms plan with send times, plus a holding statement for when something goes wrong | Comms owner | Blocker | T2 | | |
| PE5 | People whose daily work changes have what they need on day one | Short guide or training delivered before launch | Business owner | Advisory | T2 | | |
| PE6 | More than one person can run the deploy and the rollback | A second operator completed a dry run | Launch owner | Blocker | T3 | | |

### Process

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| PR1 | A written runbook covers deploy, verify, and rollback, and someone other than its author has followed it | Runbook link and the name of who tested it | Builder | Blocker | T1 | | |
| PR2 | Rollback is tested in practice, with a defined trigger and a named person who can call it | Dry-run date, measured time to roll back, and the trigger metric | Launch owner | Blocker | T1 | | |
| PR3 | The go or no-go decision is recorded | Decision log entry with date, attendees, conditions, and owners | Launch owner | Blocker | T1 | | |
| PR4 | A post-launch review is booked | Calendar holds at 7 and 30 days to compare results with the thresholds in VA3 | Launch owner | Advisory | T1 | | |
| PR5 | The change is approved through your normal change process and clears any freeze window | Change record reference | Launch owner | Blocker | T2 | | |
| PR6 | Rollout is staged: a pilot, then waves, with a checkpoint between each | Wave plan with entry and exit criteria for each wave | Launch owner | Blocker | T2 | | |
| PR7 | Audit evidence is captured as you go wherever the change touches a control | Approvals, test results, and access changes saved where auditors will look for them | Compliance owner | Blocker | T3 | | |

### Data

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| DA1 | You know what data it reads, writes, stores, and sends, and how sensitive each item is | Data flow table with a classification for each item | Data owner | Blocker | T1 | | |
| DA2 | A backup exists and a restore has been tested before the change | Restore test timestamp | Builder | Blocker | T2 | | |
| DA3 | Rollback covers the data, not only the code | A written answer for records created or changed between launch and rollback | Data owner | Blocker | T2 | | |
| DA4 | If data is migrated, it is reconciled before cutover is declared done | Counts, totals, and sample checks signed off by the data owner | Data owner | Blocker | T2 | | |
| DA5 | Retention, deletion, and privacy rules are applied, and no production personal data sits in test environments | Retention settings or a policy reference | Data owner | Blocker | T2 | | |
| DA6 | Downstream consumers are told and tested | List of reports, dashboards, and integrations that use this data, each confirmed | Data owner | Advisory | T2 | | |

### Architecture

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| AR1 | Security and data review is done by someone other than the builder | Review sign-off with each finding fixed or formally accepted | Security reviewer | Blocker | T1 | | |
| AR2 | Dependencies are mapped, each with an owner and a known failure behavior | Dependency list stating what happens when each one is down | Builder | Blocker | T2 | | |
| AR3 | It can be switched off without a deploy | Feature flag or kill switch, toggled in a test | Builder | Blocker | T2 | | |
| AR4 | Timeouts, retries, and graceful degradation are designed, not left at defaults | Design note covering each external call | Builder | Advisory | T2 | | |
| AR5 | It handles expected load plus the launch spike | Load test result against a stated target | Builder | Blocker | T3 | | |
| AR6 | Key design decisions are written down with the options considered | Decision record, aligned with any architecture review board you have | Builder | Advisory | T3 | | |

### Technology

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| TE1 | Monitoring and alerts are live before launch and reach the person on call | A test alert fired and was received | Operations lead | Blocker | T1 | | |
| TE2 | Spend is capped or alerted | Budget alert or usage cap configured | Launch owner | Advisory | T1 | | |
| TE3 | Production configuration matches what was tested, with no manual-only steps | Configuration diff or infrastructure-as-code reference | Builder | Blocker | T2 | | |
| TE4 | Access follows least privilege, and temporary launch access has an expiry | Access list and a revoke date | Security reviewer | Blocker | T2 | | |
| TE5 | Vendor contracts, licenses, and support contacts are in place for third-party tools | Contract or SLA reference and the vendor escalation contact | Launch owner | Advisory | T2 | | |
| TE6 | Logs record who did what, and they are retained | Sample log entry and the retention setting | Operations lead | Blocker | T3 | | |

### AI and automation add-on

Apply when the release includes an AI agent or an automation; tiers still apply.

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| AI1 | The action ladder is defined: what it may read, draft, write, send, or spend | Permissions table, with a person approving every write, send, and spend until the agent earns more | Business owner | Blocker | T1 | | |
| AI2 | It is tested on real examples against a pass mark agreed before testing | Evaluation set, results, and the threshold | Builder | Blocker | T1 | | |
| AI3 | Code handles the cases with known answers; the model handles judgment | Design note showing which steps are rules and which are model calls | Builder | Advisory | T1 | | |
| AI4 | Net value is measured, and the workflow is retired if it does not pay | Time saved minus review and rework, checked at 30 days | Business owner | Advisory | T1 | | |
| AI5 | Model and prompt versions are pinned, and changes go through review | Version references and the change path | Builder | Blocker | T2 | | |
| AI6 | It fails safe when the model is down or its output fails validation | Tested fallback path | Builder | Blocker | T2 | | |
| AI7 | You know what data goes to model providers and how they keep it | Data sent per call, with provider retention and training settings verified | Data owner | Blocker | T2 | | |
| AI8 | Untrusted input cannot trigger actions | A test showing instructions inside emails, pages, or documents are treated as data | Security reviewer | Blocker | T2 | | |
| AI9 | Run cost has a ceiling and an alert | Per-run and daily caps configured | Launch owner | Blocker | T2 | | |

## Decision rule

- **GO:** every Blocker at or below your tier has evidence.
- **GO WITH CONDITIONS:** every Blocker passes; each open Advisory has an owner and a date.
- **NO-GO:** any Blocker without evidence.

Unknown counts as no.

## Where this comes from

Built from the release gates I have set up and run across fintech and SaaS delivery portfolios, extended for AI agents and automation.

## Further reading

Public references for background, not endorsements.

- [AWS Operational Readiness Reviews](https://docs.aws.amazon.com/wellarchitected/latest/operational-readiness-reviews/wa-operational-readiness-reviews.html)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
