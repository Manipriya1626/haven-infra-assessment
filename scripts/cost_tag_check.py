"""
B1, part 2. Check cost attribution in a Terraform JSON plan.

Read fixtures/plan.json for the shape of a `terraform show -json` plan: a `resource_changes`
list, where each entry has a `type`, an `address`, and `change.after`.

Rules for check_plan():
  - Looks at every resource whose `change.actions` includes "create" or "update". A replace
    shows up as ["delete", "create"], so it counts. Skip everything else: "no-op", "read" and
    a pure "delete".
  - Only checks resources that can carry tags. An entry is taggable when `change.after` has a
    `tags` key (its value may be null or {}). An entry with no `tags` key, such as a lifecycle
    configuration, is not taggable and must not be flagged.
  - Reads a resource's effective tags from `tags_all` when that key is present, and from `tags`
    otherwise (provider default_tags only show up in `tags_all`).
  - Fails (returns a non-zero exit code) if the effective tags are missing `landlord_account_id`
    or it is blank. That tag identifies the real billing unit, per README.md's domain model,
    not whatever tag the resource happens to already carry.
  - Is idempotent: running this twice against the same plan file produces the same result,
    with no duplicate output and no flipped pass/fail.
  - Prints which specific resource address(es) are missing the tag.

Run manually: python scripts/cost_tag_check.py fixtures/plan.json
"""

import argparse
import json
import sys
from pathlib import Path


def missing_addresses(plan: dict) -> list[str]:
    """Return each failing address once, in deterministic order."""
    if not isinstance(plan, dict) or not isinstance(plan.get("resource_changes"), list):
        raise ValueError("Expected a Terraform resource_changes list")

    missing = set()
    for resource in plan["resource_changes"]:
        if not isinstance(resource, dict) or not isinstance(resource.get("change"), dict):
            raise ValueError("Invalid resource change")
        change = resource["change"]
        actions = change.get("actions")
        if not isinstance(actions, list) or not all(isinstance(a, str) for a in actions):
            raise ValueError("Invalid change actions")
        if "create" not in actions and "update" not in actions:
            continue

        after = change.get("after")
        if after is None:
            continue
        if not isinstance(after, dict):
            raise ValueError("Invalid change.after")
        if "tags" not in after:
            continue

        address = resource.get("address")
        if not isinstance(address, str) or not address.strip() or not address.isprintable():
            raise ValueError("Invalid resource address")
        tags = after.get("tags_all", after["tags"])
        account = tags.get("landlord_account_id") if isinstance(tags, dict) else None
        if not isinstance(account, str) or not account.strip():
            missing.add(address)

    return sorted(missing)


def check_plan(plan_path: str) -> int:
    """Exit 0 for compliance, 1 for violations and 2 for unreadable plans."""
    try:
        missing = missing_addresses(json.loads(Path(plan_path).read_bytes()))
    except (OSError, ValueError, RecursionError):
        print("Cannot read a valid Terraform JSON plan.", file=sys.stderr)
        return 2
    for address in missing:
        print(address)
    return 1 if missing else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Check landlord account tags.")
    parser.add_argument("plan_path")
    sys.exit(check_plan(parser.parse_args().plan_path))
