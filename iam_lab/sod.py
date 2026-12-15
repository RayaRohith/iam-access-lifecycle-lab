"""Separation of duties: flag users holding conflicting entitlements."""
from collections import defaultdict


def find_violations(access, policy):
    held = defaultdict(set)
    for row in access:
        held[row["employee_id"]].add(row["entitlement"])
    out = []
    for eid, ents in sorted(held.items()):
        for rule in policy["sod_rules"]:
            a, b = rule["conflict"]
            if a in ents and b in ents:
                out.append({"employee_id": eid, "rule_id": rule["id"],
                            "description": rule["description"], "entitlements": f"{a} + {b}"})
    return out
