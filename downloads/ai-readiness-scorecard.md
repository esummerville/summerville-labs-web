# AI workflow readiness scorecard

Decide whether a workflow should get an AI agent, and how much that agent should be allowed to do.

- Source: https://summervillelabs.com/frameworks/ai-readiness-scorecard
- License: Free to use and adapt under CC BY 4.0. Please keep this credit: Summerville Labs, summervillelabs.com. License deed: https://creativecommons.org/licenses/by/4.0/
- Aligned with: AWS AI Business Strategist domains: Strategy and value · Readiness and transformation
- When to use: Before you buy a tool, start a pilot, or build an agent.
- Who is in the room: The workflow owner, someone who does the work every week, and whoever approves data access.
- Format: 12 questions scored 0 to 2, plus the action ladder.

## How to use this with Claude or another AI assistant

Attach this file, then send the prompt below with the brackets filled in.

> Score this workflow with the attached scorecard: [describe the workflow, who does it, how often, and which systems and data it touches]. Ask me up to five questions where you lack information. Then score each item 0 to 2 with a one-line reason, total the score, apply the stop rules, and recommend the lowest rung on the action ladder that still delivers value. Score lower when you are unsure.

## How to use it

1. Pick one workflow. Score it, not the whole department.
2. Score each question 0, 1, or 2. When unsure, score lower.
3. Total the score, then apply the stop rules.
4. If you build, start at the lowest rung of the action ladder that still delivers value.

## The questions

For each question, the Evidence column holds the scoring anchors: 0 / 1 / 2.

### Value

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| VA1 | How often does the work happen? | 0: monthly or less · 1: weekly · 2: daily or more | Workflow owner | Scored | All | | |
| VA2 | Is the value at stake measured? | 0: nobody has measured it · 1: estimated · 2: measured, and someone owns the number | Workflow owner | Scored | All | | |

### People

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| PE1 | Does an owner want this? | 0: no owner · 1: an owner, but a skeptical team · 2: an owner and a team asking for it | Workflow owner | Scored | All | | |
| PE2 | Is someone available to review outputs in the first month? | 0: no · 1: part-time, informally · 2: a named reviewer with time set aside | Workflow owner | Scored | All | | |

### Process

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| PR1 | Is the process written down? | 0: it lives in someone's head · 1: partly documented · 2: documented and followed | Workflow owner | Scored | All | | |
| PR2 | How stable is it? | 0: it changes often, or exceptions are the norm · 1: some exceptions · 2: stable, with rare and known exceptions | Workflow owner | Scored | All | | |

### Data

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| DA1 | Can a system reach the inputs? | 0: paper, screenshots, or memory · 1: exports or email · 2: API or database access | Data owner | Scored | All | | |
| DA2 | Is use of this data cleared? | 0: sensitive or regulated data with no approval path · 1: sensitive, with a known approval path · 2: cleared, or low sensitivity | Data owner | Stop rule | All | | |

### Architecture

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| AR1 | Can actions happen through APIs instead of screen clicks? | 0: screen only · 1: partly · 2: fully through APIs | Builder | Scored | All | | |
| AR2 | Can a mistake be caught or undone? | 0: irreversible and unreviewed · 1: reversible with effort · 2: drafts or an approval step before anything lands | Builder | Stop rule | All | | |

### Technology

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| TE1 | Do you have an approved platform and accounts to run it? | 0: nothing approved · 1: tools exist but are not approved for this data · 2: approved and provisioned | IT or security owner | Scored | All | | |
| TE2 | Can you see what it did? | 0: no logs · 1: partial logs · 2: a full audit trail | IT or security owner | Scored | All | | |

## Scoring

- **18 to 24 · Build:** start with drafts and human approval.
- **11 to 17 · Fix first:** close every 0 before you build.
- **0 to 10 · Not yet:** document and stabilize the process. Automating it now encodes the mess.
- **Stop rules:** a 0 on DA2 or AR2 means stop, whatever the total.

### The action ladder

1. **Read:** look things up and summarize.
2. **Draft:** prepare work that a person reviews and sends.
3. **Write:** change records in a system.
4. **Send:** communicate outside the team.
5. **Spend:** commit money or resources.

**Rule:** Start at the lowest rung that delivers value. Above Draft, a person approves every action until the agent has earned promotion. Promotion criteria (for example, a run of approved actions with no edits) are agreed with the owner in advance, and promotion can be revoked.

## Where this comes from

The same gates I apply before I let an agent take any action in the systems I build.

## Further reading

Public references for background, not endorsements.

- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
