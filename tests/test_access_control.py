from dataclasses import replace

import pytest

from app.access_control import can_access_screening_report


@pytest.mark.parametrize(
    "manager_id, report_id, allowed",
    [
        ("pm-001", "rep-002", False),
        ("pm-001", "rep-001", True),
        ("pm-001", "rep-003", True),
        ("pm-002", "rep-001", False),
        ("pm-002", "rep-002", True),
        ("pm-002", "rep-003", False),
    ],
)
def test_account_boundary(
    manager_id, report_id, allowed, property_managers, screening_reports, properties, tenants
):
    actor = next(m for m in property_managers if m.id == manager_id)
    report = next(r for r in screening_reports if r.id == report_id)
    assert can_access_screening_report(
        actor, report, properties=properties, tenants=tenants
    ) is allowed


def test_incomplete_or_ambiguous_chain_is_denied(
    property_managers, screening_reports, tenants, properties
):
    manager = property_managers[0]
    report = screening_reports[0]
    conflicting_tenant = replace(tenants[0], property_id=properties[1].id)
    conflicting_property = replace(properties[0], landlord_account_id="la-002")

    for known_tenants, known_properties in [
        ([], properties),
        (tenants, []),
        ([*tenants, conflicting_tenant], properties),
        (tenants, [*properties, conflicting_property]),
    ]:
        assert can_access_screening_report(
            manager, report, properties=known_properties, tenants=known_tenants
        ) is False


def test_only_a_scoped_manager_can_read_reports(
    property_managers, screening_reports, tenants, properties
):
    unscoped = replace(property_managers[0], landlord_account_id=" ")
    unowned = replace(properties[0], landlord_account_id=" ")
    for actor in [None, tenants[0], properties[0]]:
        assert can_access_screening_report(
            actor, screening_reports[0], properties=properties, tenants=tenants
        ) is False
    assert can_access_screening_report(
        unscoped, screening_reports[0], properties=[unowned], tenants=tenants
    ) is False
