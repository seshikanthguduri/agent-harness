# Validation

Real captured output, run locally against the shipped fixtures. Nothing here is illustrative; every block is a command that ran.

## Manifest guards, fail fixture (exit 1)

```
guards/fixtures/fail.yaml K8S003 Namespace payments is missing the required label 'owner'. Fix: add 'owner: <value>' under metadata.labels; ownership and environment labels are how cost, paging and policy find a namespace. Source: docs/case-study.md#guard-catalogue
guards/fixtures/fail.yaml K8S003 Namespace payments is missing the required label 'environment'. Fix: add 'environment: <value>' under metadata.labels; ownership and environment labels are how cost, paging and policy find a namespace. Source: docs/case-study.md#guard-catalogue
guards/fixtures/fail.yaml K8S002 container worker in Deployment payments-worker uses an unpinned image 'registry.example.com/payments/worker:latest'. Fix: pin the image to an immutable tag or digest (image: repo/app:1.4.2 or repo/app@sha256:...); an unpinned image makes every rollout a different deployment. Source: docs/case-study.md#guard-catalogue
guards/fixtures/fail.yaml K8S001 container worker in Deployment payments-worker has no resource requests or limits. Fix: set resources.requests and resources.limits for cpu and memory; an unbounded container is how one workload starves a node and takes its neighbours with it. Source: docs/case-study.md#guard-catalogue
guards/fixtures/fail.yaml K8S004 ConfigMap payments-config carries a secret-looking key 'DATABASE_PASSWORD' in plain data. Fix: move the value into a Secret managed by an external secrets operator or a vault, and reference it; ConfigMaps are not access controlled like Secrets. Source: docs/case-study.md#guard-catalogue
```

## Manifest guards, pass fixture (exit 0)

```
check_manifests: all guards passed
```

## Terraform guards, fail plan (exit 1)

```
aws_db_instance.orders TF001 plan destroys protected resource type aws_db_instance and the address is not in the destroy allowlist. Fix: if this destroy is intended, add the exact address to guards/destroy-allowlist.txt as part of this change so the decision is in the diff; if it is not intended, stop and fix the plan. Source: docs/case-study.md#guard-catalogue
aws_lambda_function.pricing TF002 resource is missing the required tag 'Owner'. Fix: set tags.Owner; ownership and environment tags are how cost allocation, paging and policy find a resource. Source: docs/case-study.md#guard-catalogue
```

## Terraform guards, pass plan (exit 0)

```
check_terraform: all guards passed
```

## Verifier, three-state run (exit 1: one FAIL)

```
step: verifier self-test
  PASS      true passes
  FAIL      false fails (exit 1)
  UNCHECKED missing tool is unchecked (command not found)
  on failure: report the failing criterion and stop
summary: 1 passed, 1 failed, 1 unchecked
```

## Test suite

```
PASS test_manifests_fail_fixture_trips_every_rule
PASS test_manifests_pass_fixture_is_clean
PASS test_terraform_allowlist_admits_the_destroy
PASS test_terraform_fail_plan_trips_destroy_and_tags
PASS test_terraform_pass_plan_is_clean
PASS test_verify_reports_three_states
PASS test_verify_unchecked_is_never_a_pass
```

## Honest scope

Fixtures are small by design: one fixture per rule, so a reader can see exactly which input trips which guard. The verifier's example run sheet uses true, false, and a missing command to prove the three states are reported distinctly.
