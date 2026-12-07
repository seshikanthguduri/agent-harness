# Plan: The Harness (working title)

Reference: Daniel H. Fong, "We Let AI Agents Run Our ingress-nginx Migration. Here's the Harness That Kept Production Up" (Dec 6, 2026)
https://blog.danielhfong.com/posts/2026-12-06-we-let-ai-agents-run-our-ingress-nginx-migration

User direction (Dec 6, 2026): use this approach for the next build.

## The approach, distilled

Core claim: the model did not make it safe, the harness did. An agent can act alone only as far as you can check its work.

Five principles:
1. Put everything into code. A rule in a document is a suggestion. A rule in a check is a fact.
2. Every check fails with its fix. One line: what is wrong, how to fix it, why the rule exists.
3. Never pass what you did not check. Report it as unchecked.
4. Human time goes into the plan, and only the plan. Agents do and review everything after it.
5. Every surprise becomes a guard, a rule, or nothing.

Mechanics worth copying:
- Plan file as the agent's memory: facts, a numbered decision ledger, every step with a machine-checkable "done when", recovery named in advance (retry, roll back, fix, stop only for a new decision).
- Review the rendered diff, not the raw files.
- Post-change verification job; unchecked is reported as unchecked, never as a pass.
- Learn loop after every run: surprise -> guard (if a file can show it), rule with "Why no guard" (if it needs judgment), or nothing.

## Our version (honest to our stack and record)

His stack is GitLab CI, Terraform, Kubernetes. Not Argo CD (never used in production; do not claim it). The migration story is theirs; the harness pattern is the transferable part.

Repo: `agent-harness` (public, MIT)
- `guards/` — small check scripts for Terraform and Kubernetes changes, each failing with the one-line format: location, rule id, what is wrong, Fix:, Source:. Examples:
  - k8s manifest missing resource limits
  - image tag is `latest` or unpinned
  - terraform plan deletes a resource without a guard annotation
  - namespace missing required labels
  - secret material in a plain ConfigMap or manifest
- `plan/PLAN_TEMPLATE.md` — the plan file format: facts, decision ledger, steps with "done when", recovery column, open items.
- `verify/verify.py` — post-change checker: runs the done-when checks, reports pass / fail / UNCHECKED distinctly.
- `.gitlab-ci.yml` — guards as CI jobs on merge requests.
- `docs/case-study.md` — recruiter-facing writeup in the case-study format: problem, options, recommendation, risks, validation with real captured output.
- Tests for the guards (pass and fail fixtures), stdlib only where practical.

Article (Medium, his format: generated header, section headings, diagrams with captions, free):
Working title: "The Model Did Not Make It Safe. The Harness Did."
Angle: what Fong's ingress migration proves about agent work in platform engineering, translated to a GitLab and Terraform world, with the guard framework as the working artifact. Credit the reference openly.

## Done when (for the build itself, per the approach)

- Guards run locally and in the included GitLab CI config; each failure prints the fix line.
- verify.py reports UNCHECKED for a step it could not check (tested).
- Tests pass; README renders; validation doc holds real captured output.
- No claims beyond the artifact: a reference implementation and a pattern, not an EWS production system.

## Open decisions for the user

1. Repo name: agent-harness, harness-guards, or checked-agent?
2. Article: companion piece like the last two, or fold the harness into the secrets series as line 4? (Recommendation: standalone companion; the harness is a different topic.)
