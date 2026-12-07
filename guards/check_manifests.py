#!/usr/bin/env python3
"""Kubernetes manifest guards.

Every guard failure is one line:

    <file> <RULE-ID> <what is wrong>. Fix: <how to fix it>. Source: <why the rule exists>

That format is the interface. An agent (or a person) reading the failure
does not need to know the reasoning behind the rule; the fix is in the line,
and the source points at the reasoning for anyone who wants it.

Rules:
  K8S001  a container has no resource requests or limits
  K8S002  a container image is unpinned or uses the latest tag
  K8S003  a Namespace is missing a required label (owner, environment)
  K8S004  secret-looking material sits in a ConfigMap

Usage: check_manifests.py <file-or-dir> [...]
Exit code: 0 when every guard passes, 1 when any guard fails.
"""

import sys
from pathlib import Path

import yaml

REQUIRED_NAMESPACE_LABELS = ("owner", "environment")
SECRET_KEY_HINTS = ("password", "passwd", "secret", "token", "api_key", "apikey", "private_key")


def line(rule, path, what, fix, source):
    return f"{path} {rule} {what}. Fix: {fix}. Source: {source}"


def containers_of(doc):
    spec = (doc.get("spec") or {})
    template = spec.get("template") or {}
    tspec = template.get("spec") or {}
    found = []
    for key in ("containers", "initContainers"):
        for c in tspec.get(key) or []:
            found.append(c)
    # Pod kind carries its containers directly under spec
    for key in ("containers", "initContainers"):
        for c in spec.get(key) or []:
            if isinstance(c, dict) and "name" in c:
                found.append(c)
    return found


def check_doc(doc, path, failures):
    if not isinstance(doc, dict):
        return
    kind = doc.get("kind", "")
    name = (doc.get("metadata") or {}).get("name", "<unnamed>")

    if kind == "Namespace":
        labels = (doc.get("metadata") or {}).get("labels") or {}
        for required in REQUIRED_NAMESPACE_LABELS:
            if required not in labels:
                failures.append(line(
                    "K8S003", path,
                    f"Namespace {name} is missing the required label '{required}'",
                    f"add '{required}: <value>' under metadata.labels; ownership and environment labels are how cost, paging and policy find a namespace",
                    "docs/case-study.md#guard-catalogue",
                ))

    if kind == "ConfigMap":
        data = doc.get("data") or {}
        for key in data:
            lowered = str(key).lower()
            if any(hint in lowered for hint in SECRET_KEY_HINTS):
                failures.append(line(
                    "K8S004", path,
                    f"ConfigMap {name} carries a secret-looking key '{key}' in plain data",
                    "move the value into a Secret managed by an external secrets operator or a vault, and reference it; ConfigMaps are not access controlled like Secrets",
                    "docs/case-study.md#guard-catalogue",
                ))

    for container in containers_of(doc):
        cname = container.get("name", "<unnamed>")
        image = container.get("image", "")
        if not image or ":" not in image.rsplit("/", 1)[-1] or image.endswith(":latest"):
            failures.append(line(
                "K8S002", path,
                f"container {cname} in {kind} {name} uses an unpinned image '{image or '<none>'}'",
                "pin the image to an immutable tag or digest (image: repo/app:1.4.2 or repo/app@sha256:...); an unpinned image makes every rollout a different deployment",
                "docs/case-study.md#guard-catalogue",
            ))
        resources = container.get("resources") or {}
        if not (resources.get("requests") and resources.get("limits")):
            failures.append(line(
                "K8S001", path,
                f"container {cname} in {kind} {name} has no resource requests or limits",
                "set resources.requests and resources.limits for cpu and memory; an unbounded container is how one workload starves a node and takes its neighbours with it",
                "docs/case-study.md#guard-catalogue",
            ))


def check_file(path):
    failures = []
    try:
        docs = list(yaml.safe_load_all(Path(path).read_text()))
    except yaml.YAMLError as exc:
        return [line("K8S000", path, f"file does not parse as YAML ({exc.__class__.__name__})",
                     "fix the YAML syntax; an unparseable manifest is an unchecked manifest",
                     "docs/case-study.md#guard-catalogue")]
    for doc in docs:
        check_doc(doc, path, failures)
    return failures


def iter_inputs(paths):
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            yield from sorted(p.rglob("*.yaml"))
            yield from sorted(p.rglob("*.yml"))
        else:
            yield p


def main(argv):
    if not argv:
        print("usage: check_manifests.py <file-or-dir> [...]", file=sys.stderr)
        return 2
    failures = []
    for path in iter_inputs(argv):
        failures.extend(check_file(str(path)))
    for failure in failures:
        print(failure)
    if failures:
        print(f"check_manifests: {len(failures)} guard failure(s)", file=sys.stderr)
        return 1
    print("check_manifests: all guards passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
