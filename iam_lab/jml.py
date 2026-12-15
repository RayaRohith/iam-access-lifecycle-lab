"""Joiners-movers-leavers: compare HR status and role model with current access,
and produce provisioning / deprovisioning actions (least privilege)."""
from collections import defaultdict
from .model import entitlements_for


def plan_actions(hr, access, policy):
    held = defaultdict(set)
    for row in access:
        held[row["employee_id"]].add((row["application"], row["entitlement"]))

    actions = []
    for person in hr:
        eid, status = person["employee_id"], person["status"]
        target = set() if status == "leaver" else entitlements_for(person["job_title"], policy)
        current = held.get(eid, set())
        for app, ent in sorted(target - current):
            actions.append(_action("GRANT", person, app, ent))
        for app, ent in sorted(current - target):
            actions.append(_action("REVOKE", person, app, ent))
    return actions


def _action(kind, person, app, ent):
    reason = {
        "joiner": "Joiner: birthright access for role",
        "mover": "Mover: align access to new role",
        "leaver": "Leaver: remove all access",
    }.get(person["status"], "Drift: access does not match role model")
    return {
        "action": kind,
        "employee_id": person["employee_id"],
        "name": person["name"],
        "status": person["status"],
        "application": app,
        "entitlement": ent,
        "reason": reason,
        "approver": person["manager_id"],
    }
