# Plan: <change name>

The plan is the agent's memory. Sessions forget; this file does not. Every
session working this change starts by reading it. Human time goes here, and
only here: what to do, why, and what done looks like.

## Facts

- <what exists today, with the numbers that matter>
- <constraints: windows, blast radius, owners>

## Decision ledger

Numbered. Every decision, who made it, and when. Later sessions follow the
ledger; they do not relitigate it.

| # | Decision | Decided by | Date |
|---|----------|------------|------|
| 1 | | | |

## Steps

Every step carries a "done when" a machine can check, and the recovery to
use when a criterion fails. A step without a checkable done-when is a step
that comes back to a human.

### Step 1: <name>

Done when:
- [ ] <criterion, checkable by a command or a query>
- [ ] <criterion>

Recover: <retry | roll back to <state> | fix and continue>. Stop and ask
only when the fix needs a decision this plan does not cover.

May the agent do this step alone? <yes | no, and why>

## Not covered

An explicit list of what this plan does not decide. Anything an agent meets
that lands here stops and comes back to a human.

- <open item>

## Surprises log

After each run: anything that surprised the agent. Each entry becomes a
guard (a file can show it), a rule with its "Why no guard" (it needs
judgment), or nothing (it cannot recur).

| Surprise | Became |
|----------|--------|
| | |
