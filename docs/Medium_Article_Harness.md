# The Model Did Not Make It Safe. The Harness Did.

## What a 7,200-Ingress migration, run by AI agents, teaches platform teams about checking agent work

A team at FeedMe recently let AI agents run one of the least forgiving changes in platform work: migrating every entry point on their AWS clusters off ingress-nginx, which the Kubernetes project has retired, and onto Envoy Gateway. About 7,200 Ingresses. Thirty-four controller instances. Roughly 500 pull requests. Production stayed up.

Daniel H. Fong wrote the migration up, and his conclusion is the sentence I have not been able to put down since I read it: the model did not make it safe. The harness did.

I spend my days on the other side of that sentence. I run platform infrastructure, and I increasingly hand real change work to agents: manifests, Terraform, CI configuration. The question his post answers is the one that decides whether that is responsible or reckless. Not "how good is the model?" but "how much of the agent's work can the environment check without me?"

## The pyramid, upside down

Fong frames the migration through Lauren Tan's talk "All Code Is Slop (Except Mine)", and her image is a pyramid standing on its tip. The wide top is the codebase itself: design, layout, structure. Below it, static analysis: lints, types, tests, CI. Then verification. Then prose: rules files, agent instructions. At the narrow, expensive tip: human review.

Cost rises as you go down. So the work of trusting agents is pushing judgment up the pyramid, out of prose and review and into structure and checks. Her line for what happens after a correction: every time we correct our agents, it turns into one of these deterministic checks.

That inversion explains most failed agent setups I have seen. The rules live in a document the agent may or may not apply. The review sits with a human who becomes the queue. Nothing in the environment itself can tell a good change from a plausible one.

## Five principles, and what they mean in a GitLab and Terraform world

Fong distills his harness into five principles. They are his, and they translate cleanly to a stack like mine, which is GitLab CI, Terraform, and Kubernetes rather than his GitOps setup.

**One: put everything into code.** A rule in a document is a suggestion. A rule in a check is a fact. For infrastructure this starts before any check: the change itself has to be a file change in git, because nothing can check a command typed into a cluster, and nothing records why it ran.

**Two: every check fails with its fix.** One line that says what is wrong, how to fix it, and why the rule exists. An agent reading that line does not need to understand the subsystem. It needs to follow the fix. The source pointer carries the reasoning for the human who wants it.

**Three: never pass what you did not check.** Report it as unchecked. This is the principle that keeps a harness honest at hour nine of an overnight run, when a verification step cannot reach something and a summary quietly calls it fine.

**Four: human time goes into the plan, and only the plan.** Fong's migration ran on a plan file: facts, a numbered decision ledger (140 decisions by the end), every step with success criteria a machine can check, and recovery named in advance. The agent interviews the human up front, one question at a time. After that, agents do and review everything, and they stop only for a decision the plan does not cover.

**Five: every surprise becomes a guard, a rule, or nothing.** After each run, one question: can this happen again? If a file can show it, it becomes a guard. If it needs judgment, it becomes a written rule with its reason. Otherwise, nothing is recorded. The harness grows exactly where reality has bitten it.

## What I built from it

I wanted the pattern in my hands, not just in my notes, so I built a small reference implementation of it, in the open. Three parts.

**Guards.** Check scripts for Kubernetes manifests and Terraform plans, wired as GitLab CI merge request jobs. A container with no resource limits fails. An unpinned image fails. A namespace missing its owner label fails. Secret-looking keys sitting in a ConfigMap fail, which will surprise nobody who has read my secrets writing. And a Terraform plan that destroys a protected resource type, a database, a cluster, fails unless the exact resource address sits in a destroy allowlist file, because a destroy is a decision and the decision belongs in the diff, reviewed with the change.

Every failure is one line, in his format. This one is real output from the shipped fixtures:

`fail.yaml K8S001 container worker in Deployment payments-worker has no resource requests or limits. Fix: set resources.requests and resources.limits for cpu and memory... Source: docs/case-study.md#guard-catalogue`

**The plan template.** Facts, a decision ledger, steps whose "done when" is a list of criteria a command can check, the recovery for each step, an explicit list of what the plan does not cover, and a surprises log waiting to be filled in. The template is short on purpose. The plan is the agent's memory; sessions end, the file does not.

**The verifier.** A small runner that takes a run sheet, executes each done-when command, and reports three states: PASS, FAIL, and UNCHECKED. Unchecked never folds into pass. It does not even fail the run. It just stands in the summary where nobody can miss it: 1 passed, 1 failed, 1 unchecked. That third state is the whole point. A harness that reports two states will eventually report a pass for something nobody checked, and it will do it at the worst possible moment, politely, in a summary a tired human skims.

## What this is not

It is a reference implementation with fixtures, not a production system, and the guard catalogue is a starter set, six rules. Fong's team runs 31 guards and 8 admission policies, and theirs grew the way principle five says: one surprise at a time. Mine will too, or it will stay a teaching artifact, which is also fine. The pattern is the contribution. The catalogue is local.

One more honesty note, because his post models it well: guards check shape, not intent. A change can pass every guard and still be the wrong change. That is what the plan is for, and it is why the human's hour belongs there, at the top of the work, instead of spread thin across five hundred diffs afterward.

## The rule I kept

An agent can act alone only as far as you can check its work. Everything else in the harness is machinery for extending that distance: structure so the right change is the easy one, checks that carry their own fixes, criteria written before the work starts, and a report that refuses to round unchecked up to done.

The model will keep getting better. That was never the bottleneck. The harness is.

The reference implementation, guards, plan template, verifier, and the full case study are here: https://github.com/seshikanthguduri/agent-harness

Fong's original writeup, which this piece is a response to: https://blog.danielhfong.com/posts/2026-12-06-we-let-ai-agents-run-our-ingress-nginx-migration
