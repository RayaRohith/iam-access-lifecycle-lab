from iam_lab.model import load_hr, load_access, load_policy
from iam_lab.jml import plan_actions
from iam_lab.sod import find_violations
from iam_lab.review import build_review


def setup():
    return load_hr(), load_access(), load_policy()


def test_leaver_loses_all_access():
    hr, access, policy = setup()
    acts = [a for a in plan_actions(hr, access, policy) if a["employee_id"] == "E1005"]
    assert acts and all(a["action"] == "REVOKE" for a in acts)


def test_joiner_gets_birthright():
    hr, access, policy = setup()
    acts = [a for a in plan_actions(hr, access, policy) if a["employee_id"] == "E1007"]
    assert {(a["action"], a["entitlement"]) for a in acts} == {("GRANT", "user_admin")}


def test_mover_old_access_removed():
    hr, access, policy = setup()
    acts = plan_actions(hr, access, policy)
    revoked = {a["entitlement"] for a in acts if a["employee_id"] == "E1006" and a["action"] == "REVOKE"}
    assert revoked == {"fund_ledger_read", "nav_calc"}


def test_sod_payment_conflict_detected():
    hr, access, policy = setup()
    v = find_violations(access, policy)
    assert any(x["employee_id"] == "E1004" and x["rule_id"] == "SOD-001" for x in v)


def test_review_flags_leaver():
    hr, access, policy = setup()
    rows = build_review(hr, access, policy, find_violations(access, policy))
    assert all(r["recommendation"] == "REVOKE" for r in rows if r["employee_id"] == "E1005")
