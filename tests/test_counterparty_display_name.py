from __future__ import annotations

from datetime import datetime, timezone

from app.discovery.consolidate_core import CounterpartyRecord, choose_canonical
from app.discovery.counterparty_display import VersionDisplayRow, select_display_name_version


def test_registry_name_beats_newer_evidence() -> None:
    base = datetime(2025, 1, 1, tzinfo=timezone.utc)
    rows = [
        VersionDisplayRow(id=1, name="Citi", source_kind="evidence", valid_at=base),
        VersionDisplayRow(
            id=2,
            name="Citibank N.A. (Sucursal Uruguay)",
            source_kind="registry",
            valid_at=base.replace(year=2024),
        ),
    ]
    picked = select_display_name_version(rows)
    assert picked.name == "Citibank N.A. (Sucursal Uruguay)"
    assert picked.source_kind == "registry"


def test_same_priority_picks_most_recent() -> None:
    base = datetime(2025, 6, 1, tzinfo=timezone.utc)
    rows = [
        VersionDisplayRow(id=1, name="Itau Viejo", source_kind="registry", valid_at=base),
        VersionDisplayRow(id=2, name="Itau Nuevo", source_kind="registry", valid_at=base.replace(month=7)),
    ]
    picked = select_display_name_version(rows)
    assert picked.name == "Itau Nuevo"


def test_citi_merges_with_citibank_registry_as_canonical() -> None:
    rows = [
        CounterpartyRecord(
            id=10,
            country="UY",
            slug="citi",
            kind="financial",
            name="Citi",
            subtype="bank",
            source_kind="evidence",
            has_registry=False,
        ),
        CounterpartyRecord(
            id=20,
            country="UY",
            slug="citi",
            kind="financial",
            name="Citibank N.A. (Sucursal Uruguay)",
            subtype="bank",
            source_kind="registry",
            has_registry=True,
        ),
    ]
    assert choose_canonical(rows).id == 20
    from app.discovery.consolidate_core import plan_consolidation

    plan = plan_consolidation(rows)
    assert len(plan.merges) == 1
    assert plan.merges[0].canonical_id == 20
    assert plan.merges[0].merged_id == 10