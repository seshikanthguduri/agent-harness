# Case Study: A Harness for Agent-Run Infrastructure Changes

## The problem

Platform teams are handing agents real change work: manifests, Terraform,
CI configuration. The review model does not survive the volume. A person
cannot read every diff an agent produces, and prose instructions in a rules
file are followed exactly as reliably as they are written, which is to say
variably. What scales is not more review. It is more of the judgment moved
into the environment itself: checks that run on every change, criteria that
define done before the work starts, and reporting that never upgrades an
unrun check into a pass.

The trigger for this build was a published production account: a team let
agents run a migration of about 7,200 Ingresses off ingress-nginx, roughly
500 pull requests, production up throughout. Their conclusion was that the
harness, a stack of guards, plans, and verification, is what made the agents
safe to leave alone. This repository implements that pattern in a GitLab,
Terraform, and Kubernetes shape.

## Options considered

### Option A: Prose rules and human review of every diff

An AGENTS.md style rules file plus a human reading each change. Cheapest to
start, and the first thing to fail: rules in prose are suggestions, review
quality decays with volume, and the human becomes the queue.

### Option B: Admission control only

Policies inside the cluster (OPA, Kyverno) reject bad objects at apply time.
Strong last line, weak feedback loop: the rejection arrives after the change
left the author's hands, carries no fix, and says nothing about Terraform
plans, which never reach the cluster as objects.

### Option C: Guards in CI, a plan file, and a three-state verifier (chosen)

Checks run where the change is written, in the merge request, and every
failure carries its fix. A plan file holds the decisions and the done-when
criteria so any session, agent or human, can pick the work up. After the
change, a verifier runs the criteria and reports unchecked as unchecked.
Admission control stays welcome as a backstop; it is just not the harness.

## Recommendation

Option C. It is the only option where the feedback is fast (in the MR),
actionable (the fix is in the line), and honest (three states, never two).

## Guard catalogue

| Rule | What it catches | Why it exists |
|------|-----------------|---------------|
| K8S001 | Container without resource requests or limits | An unbounded container starves its node and its neighbours |
| K8S002 | Unpinned or `latest` image | An unpinned image makes every rollout a different deployment |
| K8S003 | Namespace missing `owner` or `environment` labels | Ownership labels are how cost, paging, and policy find a namespace |
| K8S004 | Secret-looking keys in a ConfigMap | ConfigMaps are not access controlled like Secrets |
| TF001 | Destroy of a protected resource type not in the allowlist | A destroy is a decision; the allowlist makes the decision part of the diff |
| TF002 | Resource missing `Owner` or `Environment` tags | Tags are how cost allocation, paging, and policy find a resource |

Every rule ships with pass and fail fixtures. The catalogue is meant to
grow: each production surprise either becomes a guard, becomes a written
rule with its reason, or is recorded as a one-off.

## Risks and limits

- A guard catalogue is always behind reality. The surprises log in the plan
  template is the mechanism that keeps it catching up.
- The verifier executes commands from a run sheet. A run sheet is code;
  review it like code.
- Guards check shape, not intent. A change can pass every guard and still be
  the wrong change. That is what the plan, and the human time spent on it,
  is for.

## Validation

See `docs/validation.md` for captured output: both fixture sets through both
guard scripts, the verifier's three-state run, and the test suite.
