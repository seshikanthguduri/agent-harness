# The Harness: Guards, Plans, and Proof for Agent-Run Infrastructure Changes

## Recruiter overview

A working harness for letting AI agents make infrastructure changes safely:
guard checks for Kubernetes manifests and Terraform plans that fail with the
fix in the failure line, a plan-file template that carries decisions and
machine-checkable "done when" criteria across agent sessions, and a verifier
that reports PASS, FAIL, and UNCHECKED as three distinct states. Python,
standard library plus PyYAML, with tests. Built after a production migration
case study (agents moving thousands of Ingresses off a retired ingress
controller) showed the same lesson from the other side: the model did not
make it safe; the harness did.

## The problem

Agents write plausible infrastructure changes at machine speed. Prose rules
("please set resource limits") are suggestions an agent may or may not
follow, and a human reviewing every diff does not scale and quietly becomes
the bottleneck the agent was supposed to remove. The failure mode is not an
agent that writes bad YAML. It is a change nobody can check: no rule in code,
no success criterion, and a summary that calls an unrun check a pass.

## The five principles this implements

From Daniel H. Fong's writeup of the ingress-nginx to Envoy Gateway
migration his team ran with agents
([post](https://blog.danielhfong.com/posts/2026-12-06-we-let-ai-agents-run-our-ingress-nginx-migration)),
which frames Lauren Tan's "All Code Is Slop (Except Mine)" talk:

1. Put everything into code. A rule in a document is a suggestion. A rule in
   a check is a fact.
2. Every check fails with its fix. One line: what is wrong, how to fix it,
   why the rule exists.
3. Never pass what you did not check. Report it as unchecked.
4. Human time goes into the plan, and only the plan.
5. Every surprise becomes a guard, a rule, or nothing.

## What is in here

| Path | What it does |
|------|--------------|
| `guards/check_manifests.py` | Kubernetes guards K8S001 to K8S004: resource limits, pinned images, namespace labels, secrets in ConfigMaps |
| `guards/check_terraform.py` | Terraform plan guards TF001 to TF002: protected destroys gated by an allowlist file, required tags |
| `guards/destroy-allowlist.txt` | The destroy decision, written down: one exact resource address per line |
| `guards/fixtures/` | Pass and fail fixtures for both guard sets |
| `plan/PLAN_TEMPLATE.md` | The plan file: facts, decision ledger, steps with done-when criteria and recovery, a surprises log |
| `verify/verify.py` | Runs a run sheet's done-when commands and reports PASS / FAIL / UNCHECKED separately |
| `tests/test_harness.py` | 7 tests covering every guard and the verifier's three states |
| `.gitlab-ci.yml` | Guards and tests as merge request jobs |
| `docs/case-study.md` | Problem, options, recommendation, risks, guard catalogue |
| `docs/validation.md` | Real captured output from the fixtures and tests |

## A guard failure, verbatim

```
guards/fixtures/fail.yaml K8S001 container worker in Deployment payments-worker has no resource requests or limits. Fix: set resources.requests and resources.limits for cpu and memory; an unbounded container is how one workload starves a node and takes its neighbours with it. Source: docs/case-study.md#guard-catalogue
```

An agent reading that line does not need the reasoning. It needs the fix,
which is in the line, and the source for anyone who wants the reasoning.

## The verifier's three states

```
step: verifier self-test
  PASS      true passes
  FAIL      false fails (exit 1)
  UNCHECKED missing tool is unchecked (command not found)
  on failure: report the failing criterion and stop
summary: 1 passed, 1 failed, 1 unchecked
```

UNCHECKED never counts as a pass. That single rule is what keeps a harness
honest once the runs get long and nobody is watching every step.

## Run it

```bash
python3 guards/check_manifests.py guards/fixtures/pass.yaml   # exits 0
python3 guards/check_manifests.py guards/fixtures/fail.yaml   # exits 1, five fix lines
python3 guards/check_terraform.py guards/fixtures/plan-fail.json
python3 verify/verify.py verify/run-sheet.example.json
python3 tests/test_harness.py                                  # 7 tests
```

## Honest scope

This is a reference implementation of a pattern, with fixtures, not a
production system and not a claim about any employer's environment. The
guards cover a starter catalogue; a real deployment grows its catalogue the
way the fifth principle says, one surprise at a time. The verifier runs shell
commands from a run sheet you wrote; treat a run sheet with the same care as
any other code you execute.

## License

MIT
