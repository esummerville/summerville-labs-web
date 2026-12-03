# Value and kill criteria worksheet

Write down what success is worth, and when you will stop, before you build.

- Source: https://summervillelabs.com/frameworks/value-and-kill-criteria
- License: Free to use and adapt under CC BY 4.0. Please keep this credit: Summerville Labs, summervillelabs.com. License deed: https://creativecommons.org/licenses/by/4.0/
- Aligned with: AWS AI Business Strategist domain: Strategy and value
- When to use: At the start of any initiative, pilot, or automation, and again at every review date.
- Who is in the room: The decision owner, the builder, and one reviewer with nothing riding on the outcome.
- Format: A one-page worksheet, 12 checks, and the net value formula.

## How to use this with Claude or another AI assistant

Attach this file, then send the prompt below with the brackets filled in.

> Help me fill in the attached worksheet for this idea: [describe the idea, who it serves, and what you expect it to change]. Push back on vague metrics. Make me set kill criteria with numbers and a date. Calculate net value from my estimates and show the math. If my bet cannot be measured, say so.

## How to use it

1. Fill in the worksheet before work starts. Date it.
2. Measure the baseline before you change anything.
3. At the review date, compare results with the thresholds you wrote.
4. If the kill criteria trigger, stop or change the bet. Do not move the threshold.

## The worksheet

| # | Line | Your answer |
|---|---|---|
| 1 | **The bet:** We believe doing [X] for [who] will produce [result]. | |
| 2 | **Value at stake:** What success is worth per month, in hours, money, or risk. Show the math. | |
| 3 | **Success metric:** What you will measure, where the data comes from, and who reads it. | |
| 4 | **Baseline:** The value today, measured before the change. | |
| 5 | **Minimum evidence:** How much data or time before you decide. | |
| 6 | **Kill criteria:** The result that ends or rolls back the work, written now. | |
| 7 | **Cost ceiling:** The money and time you will spend before the first review. | |
| 8 | **Review date and decision owner** | |
| 9 | **Sunk cost check, asked at every review:** If we were starting today, knowing what we know, would we start this? | |

## Net value formula

> Net value = hours saved minus (review hours plus rework hours) minus (run cost divided by loaded hourly rate)

**Worked example, illustrative only:** An automation saves 20 hours a month. Review takes 4 hours and rework takes 2. Run cost is $150 a month at a loaded rate of $75 an hour, which is 2 hours. Net value is 20 minus 6 minus 2, which is 12 hours a month. Keep it only while net value stays above the threshold in your kill criteria.

## The checks

### Value

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| VA1 | The bet is written in one sentence | Completed line 1 | Decision owner | Blocker | All | | |
| VA2 | The value at stake shows its math | Completed line 2 with inputs | Decision owner | Blocker | All | | |

### People

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| PE1 | One decision owner is named | Completed line 8 | Decision owner | Blocker | All | | |
| PE2 | Results are reviewed by someone with nothing riding on the outcome | Reviewer named on the worksheet | Decision owner | Advisory | All | | |

### Process

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| PR1 | Kill criteria are written and dated before work starts | Dated line 6 | Decision owner | Blocker | All | | |
| PR2 | The review date is on the calendar | Calendar hold | Decision owner | Blocker | All | | |
| PR3 | Changing a threshold requires a new, dated worksheet | Worksheet version history | Decision owner | Advisory | All | | |

### Data

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| DA1 | The baseline is measured before the change | Baseline value with its date and source | Builder | Blocker | All | | |
| DA2 | The metric's data source is trusted by the decision owner | Source named, with a sample pulled | Builder | Blocker | All | | |

### Architecture

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| AR1 | The work can be turned off cleanly if killed | Off switch or rollback path described | Builder | Advisory | All | | |

### Technology

| ID | Check | Evidence | Owner | Gate | Tier or Phase | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| TE1 | Measurement is automated, or at least repeatable by someone else | Query, report, or written method | Builder | Advisory | All | | |
| TE2 | Spend is tracked against the cost ceiling | Budget alert or a cost report | Builder | Advisory | All | | |

## Decision rule

- **KEEP:** the success metric is met and net value is above the threshold.
- **CHANGE THE BET:** results are mixed. Write a new worksheet with a new date; do not edit the old one.
- **STOP:** the kill criteria trigger. Turn it off, record what you learned, and move on.

## Where this comes from

The discipline behind my own research and builds: success and stop criteria are written down before the first result comes in.
