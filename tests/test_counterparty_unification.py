from __future__ import annotations

from unittest.mock import patch

import pytest

from app.discovery.alias_catalog import load_alias_catalog, reset_alias_catalog_cache
from app.discovery.consolidate_core import (
    CounterpartyRecord,
    choose_canonical,
    merge_pairs_are_idempotent,
    plan_consolidation,
)
from app.discovery.counterparty_identity import canonical_slug_for_name
from app.discovery.counterparty_search import CounterpartySearchHit, dedupe_hits, query_matches_entity
from app.discovery.naming import name_aliases, normalize_name, slug_from_name


@pytest.fixture(autouse=True)
def _fresh_alias_catalog() -> None:
    reset_alias_catalog_cache()


def test_choose_canonical_alias_order_on_version_tie() -> None:
    rows = [
        CounterpartyRecord(
            id=135,
            country="MX",
            slug="aspel",
            kind="erp",
            name="Aspel SIIGO Nube",
            subtype=None,
            version_count=1,
        ),
        CounterpartyRecord(
            id=120,
            country="MX",
            slug="aspel",
            kind="erp",
            name="Aspel SAE",
            subtype=None,
            version_count=1,
        ),
    ]
    order = ("Aspel SAE", "Aspel SIIGO Nube")
    assert choose_canonical(rows, alias_name_order=order, country="MX").id == 120

    more_versions = [
        CounterpartyRecord(
            id=1,
            country="MX",
            slug="a",
            kind="erp",
            name="Aspel SAE",
            subtype=None,
            version_count=3,
        ),
        CounterpartyRecord(
            id=2,
            country="MX",
            slug="a",
            kind="erp",
            name="Aspel",
            subtype=None,
            version_count=1,
        ),
    ]
    assert choose_canonical(more_versions, alias_name_order=order, country="MX").id == 1

    tie_rank = [
        CounterpartyRecord(
            id=9,
            country="MX",
            slug="a",
            kind="erp",
            name="Aspel",
            subtype=None,
            version_count=1,
        ),
        CounterpartyRecord(
            id=3,
            country="MX",
            slug="a",
            kind="erp",
            name="Aspel",
            subtype=None,
            version_count=1,
        ),
    ]
    order_aspel_first = ("Aspel", "Aspel SAE")
    assert choose_canonical(tie_rank, alias_name_order=order_aspel_first, country="MX").id == 3


def test_itau_variants_same_slug() -> None:
    country = "UY"
    names = [
        "Banco ITAU URUGUAY S.A.",
        "Banco ITAU",
        "Itau",
    ]
    slugs = {canonical_slug_for_name(name, country=country) for name in names}
    assert slugs == {"itau"}


def test_republica_slug_without_accent_break() -> None:
    assert slug_from_name("República", country="UY") == slug_from_name("Republica", country="UY")
    assert slug_from_name("República", country="UY") == "republica"


def test_citi_and_citibank_share_canonical_slug() -> None:
    catalog = load_alias_catalog()
    slug_a = canonical_slug_for_name("Citi", country="UY", catalog=catalog)
    slug_b = canonical_slug_for_name(
        "Citibank N.A. (Sucursal Uruguay)",
        country="UY",
        catalog=catalog,
    )
    assert slug_a == slug_b


def test_brou_dash_generates_two_aliases() -> None:
    raw = "BROU - Banco de la República Oriental del Uruguay"
    parts = name_aliases(raw)
    assert "BROU" in parts
    assert "Banco de la República Oriental del Uruguay" in parts
    catalog = load_alias_catalog()
    assert (
        canonical_slug_for_name("BROU", country="UY", catalog=catalog)
        == canonical_slug_for_name(raw, country="UY", catalog=catalog)
    )


def test_monex_and_banco_monex_do_not_merge() -> None:
    rows = [
        CounterpartyRecord(
            id=1,
            country="MX",
            slug="monex-casa-de-bolsa",
            kind="financial",
            name="Monex Casa de Bolsa",
            subtype="other",
        ),
        CounterpartyRecord(
            id=2,
            country="MX",
            slug="monex",
            kind="financial",
            name="Banco Monex",
            subtype="bank",
        ),
    ]
    plan = plan_consolidation(rows)
    assert not plan.merges
    assert any("Monex" in left.name and "Monex" in right.name for left, right, _ in plan.dubious)


def test_same_name_different_countries_not_merged() -> None:
    rows = [
        CounterpartyRecord(
            id=1,
            country="UY",
            slug="santander",
            kind="financial",
            name="Santander",
            subtype="bank",
        ),
        CounterpartyRecord(
            id=2,
            country="MX",
            slug="santander",
            kind="financial",
            name="Santander",
            subtype="bank",
        ),
    ]
    plan = plan_consolidation(rows)
    assert not plan.merges
    assert plan.dubious
    assert plan.dubious[0][2] == "países distintos; no se unen"


def test_itau_three_names_resolve_to_one_counterparty() -> None:
    store: dict[str, int] = {}
    alias_index: dict[tuple[str, str], int] = {}
    next_id = 1

    def resolve(country: str, name: str) -> int:
        nonlocal next_id
        slug = canonical_slug_for_name(name, country=country)
        if slug in store:
            cp_id = store[slug]
        else:
            cp_id = None
            for alias in name_aliases(name):
                norm = normalize_name(alias, country=country)
                cp_id = alias_index.get((country.upper(), norm))
                if cp_id is not None:
                    break
            if cp_id is None:
                cp_id = next_id
                next_id += 1
                store[slug] = cp_id
        for alias in name_aliases(name):
            norm = normalize_name(alias, country=country)
            alias_index[(country.upper(), norm)] = cp_id
        return cp_id

    names = ["Banco ITAU URUGUAY S.A.", "Banco ITAU", "Itau"]
    ids = {resolve("UY", name) for name in names}
    assert len(ids) == 1
    raw_aliases: set[str] = set()
    for name in names:
        raw_aliases.update(name_aliases(name))
    assert len(raw_aliases) >= 3


def test_search_by_alias_returns_entity_once() -> None:
    hits = [
        CounterpartySearchHit(
            canonical_id=10,
            country="UY",
            kind="financial",
            slug="itau",
            name="Itau",
            subtype="bank",
            aliases=["Banco ITAU"],
        ),
        CounterpartySearchHit(
            canonical_id=10,
            country="UY",
            kind="financial",
            slug="itau",
            name="Itau",
            subtype="bank",
            aliases=["Itau"],
        ),
    ]
    merged = dedupe_hits(hits)
    assert len(merged) == 1
    assert query_matches_entity("Banco ITAU", country="UY", name="Itau", aliases=["Banco ITAU"])


def test_plan_merges_target_group_canonical() -> None:
    rows = [
        CounterpartyRecord(
            id=135,
            country="MX",
            slug="aspel-siigo-nube",
            kind="erp",
            name="Aspel SIIGO Nube",
            subtype="erp",
            version_count=1,
        ),
        CounterpartyRecord(
            id=120,
            country="MX",
            slug="aspel-sae",
            kind="erp",
            name="Aspel SAE",
            subtype="erp",
            version_count=1,
        ),
    ]
    plan = plan_consolidation(rows)
    assert len(plan.groups) == 1
    group = plan.groups[0]
    assert group.canonical.id == 120
    member_ids = {m.id for m in group.members}
    for merge in plan.merges:
        if merge.merged_id in member_ids:
            assert merge.canonical_id == group.canonical.id
    assert all(a[0] == group.canonical.id for a in plan.aliases_to_add if a[1] in {m.name for m in group.members})


def test_merge_plan_idempotent() -> None:
    from app.discovery.consolidate_core import MergeAction

    existing = {(2, 1)}
    planned = [
        MergeAction(1, 2, "x", "a", "b"),
        MergeAction(1, 3, "y", "a", "c"),
    ]
    result = merge_pairs_are_idempotent(existing, planned)
    assert len(result) == 1
    assert result[0].merged_id == 3


def test_consolidate_dry_run_does_not_apply() -> None:
    from app.discovery.consolidate import __main__ as consolidate_cli

    with (
        patch("app.discovery.consolidate.__main__.get_pool", lambda _s: None),
        patch("app.discovery.consolidate.__main__.close_pool", lambda: None),
        patch("app.discovery.consolidate.__main__.load_counterparty_records", return_value=[]),
        patch("app.discovery.consolidate.__main__.apply_consolidation_plan") as apply_mock,
    ):
        code = consolidate_cli.main([])
    assert code == 0
    apply_mock.assert_not_called()