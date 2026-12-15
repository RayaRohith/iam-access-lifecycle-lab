"""Load HR feed, current access and the role model."""
import csv
from pathlib import Path
import yaml

DATA = Path(__file__).resolve().parent.parent / "data"


def load_hr(path=DATA / "hr_feed.csv"):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def load_access(path=DATA / "current_access.csv"):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def load_policy(path=DATA / "roles.yaml"):
    with open(path) as f:
        return yaml.safe_load(f)


def entitlements_for(title, policy):
    """Return the set of (application, entitlement) a job title should have."""
    apps = policy["roles"].get(title, {})
    return {(app, ent) for app, ents in apps.items() for ent in ents}
