"""Authorize screening report reads through the tenant's current property."""

from app.models import Property, PropertyManager, ScreeningReport, Tenant


def _valid_id(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def can_access_screening_report(
    actor: PropertyManager,
    report: ScreeningReport,
    *,
    properties: list[Property],
    tenants: list[Tenant],
) -> bool:
    """Require one unambiguous ownership chain to the manager's account."""
    if not isinstance(actor, PropertyManager) or not isinstance(report, ScreeningReport):
        return False
    if not _valid_id(actor.landlord_account_id) or not _valid_id(report.tenant_id):
        return False

    matches = [tenant for tenant in tenants if tenant.id == report.tenant_id]
    if len(matches) != 1 or not _valid_id(matches[0].property_id):
        return False

    property_id = matches[0].property_id
    owners = [prop.landlord_account_id for prop in properties if prop.id == property_id]
    return len(owners) == 1 and owners[0] == actor.landlord_account_id
