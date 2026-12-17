import json
from pathlib import Path

import pytest

from scripts.cost_tag_check import check_plan, missing_addresses

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "plan.json"
EXPECTED = {
    "aws_s3_bucket.listing_media",
    "aws_lambda_function.mls_feed_sync",
    "aws_s3_bucket.scratch",
}
VALID = {"landlord_account_id": "la-001"}


def test_fixture_is_repeatable(capsys):
    for _ in range(2):
        assert check_plan(str(FIXTURE)) == 1
        assert capsys.readouterr().out.splitlines() == sorted(EXPECTED)


def test_modified_plan_at_same_path(tmp_path, capsys):
    plan = json.loads(FIXTURE.read_bytes())
    for resource in plan["resource_changes"]:
        if resource["address"] in EXPECTED:
            resource["change"]["after"]["tags"] = VALID

    copy = tmp_path / "plan.json"
    copy.write_text(json.dumps(plan))
    for _ in range(2):
        assert check_plan(str(copy)) == 0
        assert capsys.readouterr().out == ""

    address = 'module.media.aws_sqs_queue.jobs["east"]'
    queue = {
        "type": "aws_sqs_queue",
        "address": address,
        "change": {"actions": ["delete", "create"], "after": {"tags": {}}},
    }
    plan["resource_changes"].extend([queue, queue])
    copy.write_text(json.dumps(plan))
    for _ in range(2):
        assert check_plan(str(copy)) == 1
        assert capsys.readouterr().out.splitlines() == [address]


@pytest.mark.parametrize(
    "actions, after, flagged",
    [
        (["create"], {"tags": None}, True),
        (["update"], {"tags": {"landlord_account_id": " \t"}}, True),
        (["update"], {"tags": {"landlord_account_id": None}}, True),
        (["create"], {"tags": {"landlord_account_id": 5}}, True),
        (["delete", "create"], {"tags": {"tenant_id": "ten-001"}}, True),
        (["create", "delete"], {"tags": {}}, True),
        (["update"], {"tags": VALID, "tags_all": None}, True),
        (["create"], {"tags": VALID, "tags_all": {}}, True),
        (["create"], {"tags": None, "tags_all": VALID}, False),
        (["update"], {"tags": VALID}, False),
        (["create"], {"tags_all": {}}, False),
        (["create"], {}, False),
        (["delete"], None, False),
        (["read"], {"tags": {}}, False),
        (["no-op"], {"tags": {}}, False),
    ],
)
def test_change_rules(actions, after, flagged):
    resource = {"address": "example.item", "change": {"actions": actions, "after": after}}
    assert missing_addresses({"resource_changes": [resource]}) == (
        ["example.item"] if flagged else []
    )


@pytest.mark.parametrize("contents", ["{", "null", "{}", '{"resource_changes": [null]}'])
def test_bad_plan_is_an_input_error(tmp_path, capsys, contents):
    plan = tmp_path / "broken.json"
    plan.write_text(contents)
    assert check_plan(str(plan)) == 2
    captured = capsys.readouterr()
    assert captured.err and not captured.out
