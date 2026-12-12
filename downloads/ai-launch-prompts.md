# The AI Launch Playbook: the 19 prompts

A free 90-day playbook for technical and non-technical leaders.

Paste any prompt into Claude or another AI assistant and fill in the [brackets]. Each prompt asks the assistant to check with you before it assumes, so expect a few questions. Don't paste confidential data unless your company has approved the tool for it. Regulated data, such as health records or card data, needs more than approval and is past do-it-yourself: see Phase 2.

## P01 · Explain AI options to your team

Phase 0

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

Phase 0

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
- If something important is missing, ask me up to three questions first.
</rules>
```

## P03 · Draft a one-page AI use policy

Phase 0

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
- If I don't know whether we must tell customers about AI drafts, suggest a plain default and add it to the legal review list.
- If something important is missing, ask me up to three questions first.
</rules>
```

## P04 · Map a workflow

Phase 1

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
Show it as a table. Then name up to three AI candidate steps and why. If fewer qualify, say so.
</task>
<rules>
- Ask me up to five questions first if the workflow is unclear.
- List your assumptions.
</rules>
```

## P05 · Rules or AI? Pick the right tool

Phase 1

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
- If something important is missing, ask me up to three questions first.
</rules>
```

## P06 · Write the use case brief

Phase 1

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

Phase 1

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
- If something important is missing, ask me up to three questions first.
</rules>
```

## P08 · Build, buy, or partner

Phase 1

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
- If something important is missing, ask me up to three questions first.
</rules>
```

## P09 · Check your data

Phase 2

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
- If something important is missing, ask me up to three questions first.
</rules>
```

## P10 · Set the risk tier and safeguards

Phase 2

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
- Totals with no names, such as hiring counts, are reporting, not decisions about people.
- Ask me up to five questions first if needed.
</rules>
```

## P11 · Vet a vendor

Phase 2

When to use it: before you sign anything.

What you'll get: a questionnaire and a scoring sheet.

```text
You are helping me check an AI vendor before we sign.
<context>
Vendor and product: [name]
What we'll use it for: [use case]
Data it will touch: [data classes]
Industry rules that apply: [for example, health information, or "none known"]
Where we are: [not signed yet, or already paying: which plan]
</context>
<task>
Write up to 20 questions covering: how long they keep our data; whether they train on it, by default and by contract; security certifications (for example SOC 2 Type II or ISO/IEC 42001); where data is stored and processed; subprocessors; single sign-on and admin controls; audit logs; whether the product respects each user's existing permissions; what drives the price and whether we can cap it; how we leave and get our data deleted; protection if the output infringes someone's rights; and, if health information is involved, whether they'll sign a business associate agreement. Also ask whether a chat or file we delete is removed from their systems, and when. For each question, say what a good answer and a red flag look like. When I paste their answers, score them and list the gaps.
</task>
<rules>
- Marketing pages don't count as answers. Ask for contract terms or documentation.
- If we already pay for it or bought it self-serve, ask me to paste its published terms, data processing agreement, and admin settings. Answer only from what I paste, and say which one answers each question.
- For a self-serve plan we haven't bought, ask me to paste its published terms and data processing agreement, and answer from those the same way.
- If something important is missing, ask me up to three questions first.
</rules>
```

## P12 · Plan the pilot and build a test set

Phases 2 and 3

When to use it: once the design is settled.

What you'll get: a pilot plan and 20 starter test cases.

```text
You are helping me plan a small AI pilot that gives honest results.
<context>
Use case brief: [paste it]
Possible pilot users: [teams and roles]
Real examples: [paste five to ten, with names and private details removed; never regulated data such as health, card, or customer financial data]
</context>
<task>
1. Draft the pilot plan. Include the scope and a group of 5 to 20 people who represent real users, not only enthusiasts. In a team under 25, use the two or three who do the work. If one person makes the output, its readers are the pilot users. Add a four-week timeline, training by role, weekly measures with pass marks, an issue log format, and exit criteria.
2. From my examples, draft 20 starter test cases: Input, Expected answer, What counts as wrong, Difficulty. I'll swap in real cases.
</task>
<rules>
- Set pass marks before testing starts.
- Ask me up to five questions first if needed.
</rules>
```

## P13 · Model the cost and value

Phases 2 and 3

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
- If something important is missing, ask me up to three questions first.
</rules>
```

## P14 · Tell your team

Phases 3 and 4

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
- If something important is missing, ask me up to three questions first.
</rules>
```

## P15 · Run a gate review or the Day 90 decision

All phases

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

Toolkit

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
- If something important is missing, ask me up to three questions first.
</rules>
```

## P17 · Write your assistant's instructions

Build

When to use it: when you set up a project in your AI assistant, a team prompt, or an automation's AI step.

What you'll get: instructions under 400 words: a scope line, refusal rules, an unsure rule, and three examples.

```text
You are helping me write instructions for an AI assistant that will do one job for my team.
<context>
The job: [for example, draft follow-up emails from discovery-call notes]
Who will use it: [roles]
Where it will live: [a project in our AI assistant, a saved team prompt, or an automation's AI step]
Company: [size, industry, what you sell]
Data rule: [what may go in and what stays out, from Phase 2]
</context>
<task>
First, interview me. Ask up to six questions, one at a time. Cover the job, the audience, allowed sources, tone, what to refuse, when to hand off to a person, and the output format.
Then draft the instructions:
1. A scope line: what it does, and what it doesn't.
2. The sources it may use, and a rule to use nothing else.
3. Refusal rules: what to refuse, and what to say instead, including input that breaks the data rule: ask for it again without that part. If it holds regulated data, stop.
4. A rule to say when it's unsure, and to ask rather than guess.
5. When to hand off to a person, and to whom.
6. The output format: length, tone, and layout.
7. Three example inputs, each with the output you'd expect.
</task>
<rules>
- Ask before assuming. Up to six questions.
- Keep the instructions under 400 words, not counting the three short examples.
- Plain words. No jargon.
- Use made-up names and details in the examples, never real customer data.
</rules>
```

## P18 · Design your automation before you build it

Build

When to use it: before you open a no-code automation tool, with your workflow map from P04.

What you'll get: a one-page spec with the approval step, the spending cap, the off switch, and ten test cases.

```text
You are an operations analyst helping me design a small automation with one AI step, before anyone builds it.
<context>
Workflow map: [paste the map from P04]
The step AI will do: [for example, draft the follow-up email]
Risk tier: [Low, Medium, High, or Critical, from P10]
Tools we already have: [for example, email, a spreadsheet, a CRM, an AI assistant, an automation tool]
Who approves the output: [name or role]
Automation tool: [its name, or "none yet"]
Data rule: [what may go in and what stays out, from Phase 2]
</context>
<task>
Write a one-page spec with these parts:
1. Trigger: what starts it.
2. Inputs: what it reads, and from where.
3. The AI step: what it does, and the instructions it follows.
4. The approval step: who approves, how fast, and what happens if nobody answers.
5. Actions: what happens after approval.
6. Logging: what is recorded, and where.
7. Errors: what happens when a step fails, and who gets the alert.
8. Spending cap: a monthly limit on the AI account and on the automation account.
9. Off switch: how to pause it in one step, and who may do it.
10. Ten test cases: everyday ones, odd ones, two it should refuse or hand to a person, and one whose input breaks the data rule.
</task>
<rules>
- Ask me up to five questions first if anything is unclear. List your assumptions.
- If a saved prompt in our AI assistant would do the whole job, say so first. Don't design an automation we don't need.
- Label "Get help before building this" on any step that writes to a system of record: a CRM, health records, billing, or accounting.
- Label regulated data steps the same way: health, card, or customer financial data.
- Keep the approval step before anything sends, writes, or spends. Leave it out only if the risk tier is Low and I confirm.
</rules>
```

## P19 · Fix a bad answer

Phase 3

When to use it: when it gives a wrong or weak answer in testing or the pilot.

What you'll get: the likely cause, one change to make, and a test that shows whether it worked.

```text
You are helping me fix an AI assistant that gave a bad answer, one change at a time.
<context>
The instructions: [paste them]
The input: [what it was given]
The bad output: [what it gave]
The output I expected: [what a good answer looks like]
My test set: [paste it, or the five cases closest to this one]
</context>
<task>
1. Decide where the problem most likely is: the instructions, the source material, or the input. Explain why in two or three sentences.
2. Propose ONE change, the cheapest that could fix it: instructions first, then source material, then the input.
3. Write a test: the input to run again, and what the answer must contain to pass. Add two cases from the test set I pasted that must still pass after the change. If I pasted none, ask for it; don't make cases up.
</task>
<rules>
- Ask me up to three questions first if something is missing.
- One change at a time.
- If the model itself seems unable to do the job, say so, and say what to try before changing tools.
</rules>
```

---

Free to use and adapt under CC BY 4.0. Please keep this credit: Summerville Labs, summervillelabs.com.

Source: https://summervillelabs.com/start/prompts/
