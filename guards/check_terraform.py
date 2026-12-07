#!/usr/bin/env python3
"""Terraform plan guards.

Reads the JSON form of a plan (`terraform plan -out=x && terraform show -json x`)
and judges the changes before anything applies. Same failure format as the
manifest guards: one line with what is wrong, the fix, and the source.

Rules:
  TF001  a protected resource type is destroyed (or replaced, which destroys
         first) and its address is not in the destroy allowlist. The allowlist
         is the decision, written down: guards/destroy-allowlist.txt, one
         resource address per line.
  TF002  a created or updated resource that supports tags is missing a
         required tag (Owner, Environment).

Usage: check_terraform.py <plan.json> [--allowlist guards/destroy-allowlist.txt]
Exit code: 0 when every guard passes, 1 when any guard fails.
"""

import json
import sys
from pathlib import Path

PROTECTED_TYPES = {
    "aws_db_instance", "aws_rds_cluster", "aws_eks_cluster",
    "aws_elasticache_replication_group", "aws_mq_broker",
    "google_sql_database_instance", "google_container_cluster",
    "azurerm_mssql_server", "azurerm_kubernetes_cluster",
}
REQUIRED_TAGS = ("Owner", "Environment")


def line(rule, address, what, fix, source):
    return f"{address} {rule} {what}. Fix: {fix}. Source: {source}"


def load_allowlist(path):
    if not path or not Path(path).exists():
        return set()
    entries = set()
    for raw in Path(path).read_text().splitlines():
        entry = raw.strip()
        if entry and not entry.startswith("#"):
            entries.add(entry)
    return entries


def check_plan(plan, allowlist):
    failures = []
    for change in plan.get("resource_changes", []):
        address = change.get("address", "<unknown>")
        rtype = change.get("type", "")
        actions = (change.get("change") or {}).get("actions") or []
        after = (change.get("change") or {}).get("after") or {}

        destroys = "delete" in actions
        if destroys and rtype in PROTECTED_TYPES and address not in allowlist:
            failures.append(line(
                "TF001", address,
                f"plan destroys protected resource type {rtype} and the address is not in the destroy allowlist",
                "if this destroy is intended, add the exact address to guards/destroy-allowlist.txt as part of this change so the decision is in the diff; if it is not intended, stop and fix the plan",
                "docs/case-study.md#guard-catalogue",
            ))

        if actions and actions != ["no-op"] and not destroys:
            if isinstance(after, dict) and ("tags" in after or "tags_all" in after):
                merged = dict(after.get("tags") or {})
                merged.update(after.get("tags_all") or {})
                for required in REQUIRED_TAGS:
                    if required not in merged:
                        failures.append(line(
                            "TF002", address,
                            f"resource is missing the required tag '{required}'",
                            f"set tags.{required}; ownership and environment tags are how cost allocation, paging and policy find a resource",
                            "docs/case-study.md#guard-catalogue",
                        ))
    return failures


def main(argv):
    allowlist_path = "guards/destroy-allowlist.txt"
    args = []
    i = 0
    while i < len(argv):
        if argv[i] == "--allowlist" and i + 1 < len(argv):
            allowlist_path = argv[i + 1]
            i += 2
        else:
            args.append(argv[i])
            i += 1
    if len(args) != 1:
        print("usage: check_terraform.py <plan.json> [--allowlist <file>]", file=sys.stderr)
        return 2
    plan = json.loads(Path(args[0]).read_text())
    failures = check_plan(plan, load_allowlist(allowlist_path))
    for failure in failures:
        print(failure)
    if failures:
        print(f"check_terraform: {len(failures)} guard failure(s)", file=sys.stderr)
        return 1
    print("check_terraform: all guards passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
