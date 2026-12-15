"""User access review: build a reviewer worksheet with a recommendation per entitlement."""
from datetime import date
from .model import entitlements_for


def build_review(hr, access, policy, sod_violations):
    people = {p["employee_id"]: p for p in hr}
    as_of = date.fromisoformat(str(policy["review"]["as_of"]))
    dormant = policy["review"]["dormant_days"]
    sod_users = {v["employee_id"] for v in sod_violations}
    rows = []
    for a in access:
        p = people.get(a["employee_id"])
        expected = entitlements_for(p["job_title"], policy) if p else set()
        days_idle = (as_of - date.fromisoformat(a["last_used"])).days
        flags = []
        if p is None or p["status"] == "leaver":
            flags.append("leaver_or_orphan")
        if (a["application"], a["entitlement"]) not in expected:
            flags.append("outside_role")
        if days_idle > dormant:
            flags.append(f"dormant_{days_idle}d")
        if a["employee_id"] in sod_users:
            flags.append("sod_conflict")
        rows.append({
            "reviewer": p["manager_id"] if p else "IAM_TEAM",
            "employee_id": a["employee_id"],
            "name": p["name"] if p else "UNKNOWN",
            "application": a["application"],
            "entitlement": a["entitlement"],
            "last_used": a["last_used"],
            "flags": ";".join(flags) or "none",
            "recommendation": "REVOKE" if flags else "CERTIFY",
            "decision": "",
        })
    return rows
