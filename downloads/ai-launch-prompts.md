# The AI Launch Playbook: the 16 prompts

A free 90-day playbook for technical and non-technical leaders.

Paste any prompt into Claude or another AI assistant and fill in the [brackets]. Each prompt asks the assistant to check with you before it assumes, so expect a few questions. Don't paste confidential or regulated data unless your company has approved the tool for it.

## P01 · Explain AI options to your team

Phase: Phase 0

When to use it: before your team session, or when people mean different things by "AI".

What you'll get: a one-page explainer written for your team.

```text
You are a practical advisor helping a business leader explain AI to their team in plain language.
<context>
Company: [size, industry, what you sell]
Audience: [for example, my sales team of 12]
What they do day to day: [a few examples]
</context>
<task>
Write a one-page explainer covering four kinds of AI solutions: rules or simple automation, predictive models, generative assistants, and agents. For each, give what it does, two examples from this team's work, what it needs to work, and its main risk. Add "When not to use AI" with three examples from their work where a simple rule or process fix is better. End with five questions to ask before trying any AI tool.
</task>
<rules>
- Plain language. Define any technical term in one line.
- Under 500 words, with headings.
- If something important is missing, ask me up to three questions first.
</rules>
```

## P02 · Find out what's in use, then build a tool list

Phase: Phase 0

When to use it: in your first week, before you write any policy.

What you'll get: a short survey, then a tool list and request process.

```text
You are helping me learn which AI tools people at my company already use, without blaming anyone, and turn that into a tool list.
<context>
Company: [size, industry]
Software we already approve: [for example, our email and office suite, CRM]
Data we must protect: [for example, customer data, health or payment information]
</context>
<task>
Step 1: Write an anonymous survey of eight questions at most. Ask which AI tools people use, for which tasks, what kinds of data they put in, what has worked, and what they wish they could use. Keep the tone curious.
Step 2: When I paste the results, build a table with these columns: Tool, Status (Approved, Blocked, Under review), Data allowed, Conditions, Reason, Review date. Add a three-step process for requesting a new tool, including who answers and how fast.
</task>
<rules>
- Do Step 1 now. Wait for my results before Step 2.
- Flag any tool whose data handling you're unsure of, and tell me what to check.
</rules>
```

## P03 · Draft a one-page AI use policy

Phase: Phase 0

When to use it: once you know what's in use and which data you must protect.

What you'll get: a plain-language policy and a list of points for legal review.

```text
You are helping me draft a one-page AI use policy that people will actually read.
<context>
Company: [size, industry, where we operate]
Data classes: [Public, Internal, Confidential, Regulated, with examples]
Approved tools: [list, or "see our tool list"]
Who answers questions: [name or role]
</context>
<task>
Draft a one-page policy with these sections: why we use AI; what's encouraged; data that never goes into AI tools; checking AI output before you rely on it; saying when AI drafted something for customers; how to request a new tool; who to ask. Then list anything that needs legal or compliance review.
</task>
<rules>
- Plain language, under 450 words.
- Encourage safe use instead of listing threats.
- Mark it at the top as a draft for review, not legal advice.
</rules>
```

## P04 · Map a workflow

Phase: Phase 1

When to use it: in your discovery session, one workflow at a time.

What you'll get: a step-by-step map with each step tagged.

```text
You are an operations analyst helping me map a workflow to see where AI could help.
<context>
Workflow: [describe it from start to finish]
Volume: [for example, 200 quotes a month]
People involved: [roles]
Systems used: [tools, and where the data lives]
What hurts: [delays, errors, rework, boredom]
</context>
<task>
Break the workflow into five to ten steps. For each step, list who does it, roughly how long it takes, its inputs and outputs, the systems involved, and the pain. Tag each step:
- Human: needs empathy, judgment on a single case, or a relationship.
- Shared: AI drafts or flags, a person decides.
- AI candidate: high volume, repeatable, or pattern-based.
Show it as a table. Then name the top three AI candidate steps and why.
</task>
<rules>
- Ask me up to five questions first if the workflow is unclear.
- List your assumptions.
</rules>
```

## P05 · Rules or AI? Pick the right tool

Phase: Phase 1

When to use it: for each AI candidate step from P04.

What you'll get: the simplest tool for each step, with the reason.

```text
You are helping me choose the simplest tool that will do each job.
<context>
Steps to check: [paste the AI candidate steps]
Data available: [the records or documents that exist]
</context>
<task>
For each step, ask these questions in order and stop at the first yes:
1. Can the right answer be written down in advance, and will it stay true? Then use rules or simple automation.
2. Does it predict a number, label, or ranking from past records? Then use a predictive model.
3. Does it read, write, or summarize text? Then use a generative assistant.
4. Must it act in other systems without a person approving each step? Then it needs an agent. Explain why nothing simpler will do.
Give a table: Step, Solution type, Why, Data needed, What would change your answer.
</task>
<rules>
- When it's close, choose the simpler option.
- Say so plainly if a step doesn't need AI.
</rules>
```

## P06 · Write the use case brief

Phase: Phase 1

When to use it: once you've picked a candidate.

What you'll get: a one-page brief your sponsor can approve.

```text
You are helping me write a one-page use case brief that a busy executive can approve or reject.
<context>
The problem: [describe it]
Who it affects: [teams, customers]
How we measure it today: [or "we don't yet"]
Limits: [budget range, deadline, data limits]
</context>
<task>
Draft the brief:
1. Outcome: one sentence with no technology in it.
2. What the AI does.
3. How the work changes.
4. The main business measure, how we'll record a baseline (measure today's process the same way for two to four weeks), and the target.
5. Two measures that must not get worse.
6. Stop criteria: the result and date that would make us stop.
7. Owner, users, and the data needed.
8. Top three risks.
9. The first 30 days.
</task>
<rules>
- Push back if my outcome is vague or my target can't be measured.
- Ask me up to five questions first if anything important is missing.
</rules>
```

## P07 · Score and rank your use cases

Phase: Phase 1

When to use it: when you have three or more candidates.

What you'll get: a ranked list with honest reasons.

```text
You are a skeptical advisor helping me rank AI use cases. Don't flatter the ideas.
<context>
Candidates: [paste each one with its one-line outcome]
Our strategy this year: [one or two sentences]
Our appetite for risk: [low, medium, or high]
</context>
<task>
Score each candidate from 1 to 5 on:
- Value: what it earns or saves.
- Feasibility today: the data, skills, systems, and time we have now.
- Sustainability: whether we can run, fund, and maintain it long term.
- Fit: whether it serves our strategy and suits our risk appetite.
Explain each score in one line, list the assumptions I should check, rank the candidates, and recommend one. Say what would change the ranking.
</task>
<rules>
- If two candidates are close, say so instead of forcing a winner.
</rules>
```

## P08 · Build, buy, or partner

Phase: Phase 1

When to use it: after you've chosen the use case.

What you'll get: a recommendation with the trade-offs.

```text
You are helping me decide whether to build, buy, or partner for an AI use case.
<context>
Use case brief: [paste it]
Budget range: [amount, or "unknown"]
Deadline: [date, or "flexible"]
Skills in house: [who we have]
Products we've seen: [names, or "none yet"]
Rules that apply: [for example, health or financial data, or "none known"]
</context>
<task>
Start by saying where the advantage comes from: our own data or process, or a common capability anyone can buy. Recommend build, buy, or partner on that basis, then check whether budget, deadline, skills, available products, or regulation change the answer. Give the reasons, the main risks of each path, questions to ask vendors or partners, and what would change the decision.
</task>
<rules>
- If we lack the skills, recommend buying or partnering instead of waiting to hire.
- For a first project, favor buying or configuring unless the advantage is clearly ours.
</rules>
```

## P09 · Check your data

Phase: Phase 2

When to use it: before you commit to a design.

What you'll get: a rating for each area, with fixes in order.

```text
You are reviewing whether our data is ready for an AI use case. Interview me, then rate it.
<context>
Use case: [one-line outcome]
Data sources: [systems, documents, spreadsheets]
</context>
<task>
Ask me one question at a time, ten at most. Then rate each area as Ready, Needs work, or Blocker, with the evidence:
- Complete: are the needed fields filled in?
- Consistent: does each customer have one ID across systems?
- Current: does it reflect how the work is done today?
- Representative: does it cover everyone the system will serve?
- Reachable: can the system get to it with proper access controls?
- Owned: is one person accountable for it?
Give a table, the fixes in order, who should own each fix, and whether to go ahead, narrow the scope, or pause.
</task>
<rules>
- Don't assume the data is fine. "Nobody knows" counts as Needs work.
</rules>
```

## P10 · Set the risk tier and safeguards

Phase: Phase 2

When to use it: before you build, and again whenever the use changes.

What you'll get: a risk tier, where people review, and safeguards with owners.

```text
You are helping me assess the risk of an AI use case and design safeguards. This is not legal advice.
<context>
Use case brief: [paste it]
Who is affected: [employees, customers, the public]
Data involved: [data classes, including any regulated data]
Who acts on the output: [a person reviews it, or the system acts on its own]
</context>
<task>
Assess the worst realistic wrong outcome, whether it can be undone, how often it might happen, and who acts on the output. Then give:
1. A risk tier (Low, Medium, High, or Critical) and the reason.
2. Where a person must review, and the rules for escalating.
3. Safeguards, each written as Measure, Threshold, Owner, Action.
4. What to log.
5. Questions for legal or compliance.
</task>
<rules>
- Anything that affects decisions about people (hiring, credit, housing, insurance, health care, education) or uses regulated data is at least High.
- Ask me up to five questions first if needed.
</rules>
```

## P11 · Vet a vendor

Phase: Phase 2

When to use it: before you sign anything.

What you'll get: a questionnaire and a scoring sheet.

```text
You are helping me check an AI vendor before we sign.
<context>
Vendor and product: [name]
What we'll use it for: [use case]
Data it will touch: [data classes]
Industry rules that apply: [for example, health information, or "none known"]
</context>
<task>
Write up to 20 questions covering: how long they keep our data; whether they train on it, by default and by contract; security certifications (for example SOC 2 Type II or ISO/IEC 42001); where data is stored and processed; subprocessors; single sign-on and admin controls; audit logs; whether the product respects each user's existing permissions; what drives the price and whether we can cap it; how we leave and get our data deleted; protection if the output infringes someone's rights; and, if health information is involved, whether they'll sign a business associate agreement. For each question, say what a good answer and a red flag look like. When I paste their answers, score them and list the gaps.
</task>
<rules>
- Marketing pages don't count as answers. Ask for contract terms or documentation.
</rules>
```

## P12 · Plan the pilot and build a test set

Phase: Phases 2 and 3

When to use it: once the design is settled.

What you'll get: a pilot plan and 20 starter test cases.

```text
You are helping me plan a small AI pilot that gives honest results.
<context>
Use case brief: [paste it]
Possible pilot users: [teams and roles]
Real examples: [paste five to ten, with private details removed]
</context>
<task>
1. Draft the pilot plan: scope; a group of 5 to 20 people who represent real users, not only enthusiasts; a four-week timeline; training by role; weekly measures with pass marks; an issue log format; and exit criteria.
2. From my examples, draft 20 starter test cases: Input, Expected answer, What counts as wrong, Difficulty. I'll swap in real cases.
</task>
<rules>
- Set pass marks before testing starts.
- Ask me up to five questions first if needed.
</rules>
```

## P13 · Model the cost and value

Phase: Phases 2 and 3

When to use it: at the "Safe to build" gate, then again with real pilot numbers.

What you'll get: a monthly model with the math shown.

```text
You are a careful financial analyst helping me model the cost and value of an AI use case. Don't round in my favor.
<context>
Volume: [tasks per month]
Time per task today: [minutes]
Cost per hour, including overhead: [amount]
Tool pricing: [per seat, per use, or per task]
Review time per task with AI: [minutes, estimated]
Other running costs: [upkeep, monitoring, the owner's time]
</context>
<task>
Build a monthly model with hours saved, review hours, rework hours, and running costs. Net value is the value of hours saved, minus review and rework time, minus running costs. Show the math. Give low, expected, and high scenarios, the payback time, and the three assumptions that move the result most.
</task>
<rules>
- Include running costs as well as setup.
- List every assumption.
</rules>
```

## P14 · Tell your team

Phase: Phases 3 and 4

When to use it: before the pilot starts, and again before the rollout.

What you'll get: an announcement, an honest FAQ, and a brief for champions.

```text
You are helping me tell my team about an AI change clearly and honestly.
<context>
What's changing: [describe it]
Who's affected: [teams, roles]
Dates: [pilot or rollout dates]
What it means for roles: [what changes, what stays, or "not decided yet"]
Where to ask questions: [person or channel]
</context>
<task>
Draft:
1. A short announcement: what's changing, why, the dates, what stays the same, what it means for roles, and where to ask.
2. An FAQ with eight honest questions and answers, including "Will this replace my job?".
3. A one-page brief for champions: their role, the time they get for it, and how to raise problems.
</task>
<rules>
- Plain and specific. No hype.
- If something isn't decided, say so and give the date it will be.
- Don't promise results we can't stand behind.
</rules>
```

## P15 · Run a gate review or the Day 90 decision

Phase: All phases

When to use it: at the end of each phase, and at Day 90.

What you'll get: a gate check, the gaps, and a decision memo.

```text
You are an impartial reviewer running a stage gate for an AI project.
<context>
Gate: [0 Permission to explore, 1 Worth doing, 2 Safe to build, 3 Proven in pilot, or 4 Ready to run]
Gate evidence required: [paste it from the playbook]
Evidence we have: [paste or describe it]
</context>
<task>
Mark each requirement Met (cite the evidence), Not met, or Unknown. Unknown counts as Not met. List each gap with a suggested owner and fix, then recommend pass or hold. At Gate 4, recommend SCALE (fund the rollout and the running cost), PAUSE (name the gap, the fix, and the date to decide again), or STOP (record why and free the budget), and draft a one-page decision memo.
</task>
<rules>
- Don't assume evidence I haven't given you.
- Money already spent is not a reason to continue.
</rules>
```

## P16 · Build a scorecard

Phase: Toolkit

When to use it: when you set targets, and when you report progress.

What you'll get: a scorecard with definitions, owners, and thresholds.

```text
You are helping me build a scorecard that shows early and honestly whether an AI use case is working.
<context>
Use case brief: [paste it, including the main measure and target]
Who reads the scorecard: [for example, the sponsor, monthly]
</context>
<task>
Build a scorecard with two parts:
- Early signals: use in the real workflow, quality against the test set, escalation rate, cost per task, and milestones.
- Results: the main business measure against its baseline, the measures that must not get worse, and any effect on cost or revenue.
For each measure, give a definition, data source, owner, baseline, target, how often it's reviewed, and green, amber, and red thresholds. Then flag any vanity measures (logins, prompt counts, licenses bought, training hours) and replace them.
</task>
<rules>
- Budget spent so far doesn't show progress.
</rules>
```

---

Free to use and adapt under CC BY 4.0. Please keep this credit: Summerville Labs, summervillelabs.com.

Source: https://summervillelabs.com/start/prompts/
