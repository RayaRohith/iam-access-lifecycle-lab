# IAM Access Lifecycle Lab

Identity and access management lab for a simulated financial services firm (fund accounting, payments operations, client reporting). It automates the day-to-day work of an IAM administrator: joiners-movers-leavers, role-based provisioning, separation of duties checks, user access reviews and audit evidence.

All data is synthetic. No real people, systems or credentials.

## What it does today

| Control | How it works | Output |
|---|---|---|
| Joiners-movers-leavers | Compares the HR feed with current access and the role model | `provisioning_plan.csv` (GRANT / REVOKE with reason and approver) |
| Role-based access (least privilege) | Each job title maps to birthright entitlements in `roles.yaml` | Access outside the role is flagged as drift |
| Separation of duties | Blocks toxic combinations, e.g. create and approve the same payment | `sod_violations.csv` |
| User access review | Builds a reviewer worksheet per manager with flags: leaver, outside role, dormant (60+ days), SoD conflict | `access_review.csv` (CERTIFY / REVOKE recommendation) |
| Audit evidence | Every run appends a summary to an audit log | `audit_log.jsonl` |

Sample run on the included data:

```
grants: 3   revokes: 5   sod_violations: 1   review_items: 12   flagged_for_revoke: 6
```

## Run it

```bash
pip install -r requirements.txt
python -m iam_lab.cli      # writes reports to output/
python -m pytest -q        # 5 tests: leaver, joiner, mover, SoD, review
```

Runs in dry-run mode: it plans changes, it does not make them.

## Repository layout

```
data/        hr_feed.csv, current_access.csv, roles.yaml (role model, SoD rules, review settings)
iam_lab/     model.py, jml.py, sod.py, review.py, cli.py
tests/       unit tests for each control
output/      generated reports (not committed)
```

## Roadmap

- [x] Role model, JML engine, SoD rules, access review worksheet, audit log
- [x] Unit tests and GitHub Actions CI
- [ ] **ServiceNow** (Personal Developer Instance): access request catalogue item with manager approval; approved requests feed the provisioning plan via the ServiceNow REST API
- [ ] **Microsoft Entra ID**: apply GRANT / REVOKE to Entra ID security groups through Microsoft Graph (PowerShell and Python); revoke sessions for leavers
- [ ] **SailPoint-style certification campaign**: reviewers record decisions, revocations are applied and evidenced automatically
- [ ] Privileged access: time-bound admin role with expiry and re-approval
- [ ] AI agent identities: treat service principals and AI agents as non-human identities with owners, scopes and review dates

## Control mapping

| ISO/IEC 27001:2022 | Covered by |
|---|---|
| A.5.3 Segregation of duties | SoD rules |
| A.5.15 Access control | Role model, least privilege |
| A.5.16 Identity management | Joiners-movers-leavers |
| A.5.18 Access rights | Access review, revocation of leaver and out-of-role access |
