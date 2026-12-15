"""Run the full cycle: JML plan, SoD check, access review, audit log."""
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from .model import load_hr, load_access, load_policy
from .jml import plan_actions
from .sod import find_violations
from .review import build_review

OUT = Path(__file__).resolve().parent.parent / "output"


def write_csv(path, rows):
    if not rows:
        path.write_text("")
        return
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    OUT.mkdir(exist_ok=True)
    hr, access, policy = load_hr(), load_access(), load_policy()
    actions = plan_actions(hr, access, policy)
    sod = find_violations(access, policy)
    review = build_review(hr, access, policy, sod)

    write_csv(OUT / "provisioning_plan.csv", actions)
    write_csv(OUT / "sod_violations.csv", sod)
    write_csv(OUT / "access_review.csv", review)

    audit = {
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "mode": "dry-run",
        "grants": sum(a["action"] == "GRANT" for a in actions),
        "revokes": sum(a["action"] == "REVOKE" for a in actions),
        "sod_violations": len(sod),
        "review_items": len(review),
        "flagged_for_revoke": sum(r["recommendation"] == "REVOKE" for r in review),
    }
    with open(OUT / "audit_log.jsonl", "a") as f:
        f.write(json.dumps(audit) + "\n")

    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
