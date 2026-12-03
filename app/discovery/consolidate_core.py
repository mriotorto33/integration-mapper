"""Planificación de fusión de contrapartes duplicadas."""

from __future__ import annotations

from dataclasses import dataclass, field

from app.discovery.alias_catalog import AliasCatalog, load_alias_catalog
from app.discovery.counterparty_identity import canonical_slug_for_name
from app.discovery.naming import normalize_name


@dataclass
class CounterpartyRecord:
    id: int
    country: str
    slug: str
    kind: str
    name: str
    subtype: str | None
    source_kind: str = "unknown"
    has_registry: bool = False
    version_count: int = 0
    sources: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class MergeAction:
    canonical_id: int
    merged_id: int
    reason: str
    canonical_name: str
    merged_name: str


@dataclass
class ConsolidationGroup:
    country: str
    slug: str
    members: list[CounterpartyRecord]
    canonical: CounterpartyRecord


@dataclass
class ConsolidationPlan:
    groups: list[ConsolidationGroup]
    merges: list[MergeAction]
    dubious: list[tuple[CounterpartyRecord, CounterpartyRecord, str]]
    aliases_to_add: list[tuple[int, str, str]]


def _alias_preference_rank(
    row: CounterpartyRecord,
    *,
    country: str,
    alias_name_order: tuple[str, ...] | None,
) -> int:
    if not alias_name_order:
        return 10_000
    row_norm = normalize_name(row.name, country=country)
    for idx, nombre in enumerate(alias_name_order):
        if normalize_name(nombre, country=country) == row_norm:
            return idx
    return 10_000


def pick_group_canonical(
    country: str,
    members: list[CounterpartyRecord],
    *,
    catalog: AliasCatalog,
) -> CounterpartyRecord:
    """Única entrada para elegir canónica de un grupo (plan, CLI y tests)."""
    alias_group = catalog.find_group(country, members[0].name)
    name_order = alias_group.nombres if alias_group is not None else None
    return choose_canonical(
        members,
        alias_name_order=name_order,
        country=country,
    )


def choose_canonical(
    rows: list[CounterpartyRecord],
    *,
    alias_name_order: tuple[str, ...] | None = None,
    country: str | None = None,
) -> CounterpartyRecord:
    """Registro oficial primero; luego más versiones, orden aliases.yaml, menor id."""
    if not rows:
        msg = "no hay filas para elegir canónica"
        raise ValueError(msg)
    country_u = (country or rows[0].country).upper()
    with_registry = [row for row in rows if row.has_registry or row.source_kind == "registry"]
    pool = with_registry if with_registry else rows
    return min(
        pool,
        key=lambda row: (
            -row.version_count,
            _alias_preference_rank(row, country=country_u, alias_name_order=alias_name_order),
            row.id,
        ),
    )


def identity_key(country: str, name: str, catalog: AliasCatalog) -> str:
    return canonical_slug_for_name(name, country=country, catalog=catalog)


def plan_consolidation(
    rows: list[CounterpartyRecord],
    *,
    catalog: AliasCatalog | None = None,
) -> ConsolidationPlan:
    catalog = catalog or load_alias_catalog()
    active = [row for row in rows if row.id > 0]
    buckets: dict[tuple[str, str], list[CounterpartyRecord]] = {}
    for row in active:
        key = (row.country.upper(), identity_key(row.country, row.name, catalog))
        buckets.setdefault(key, []).append(row)

    merges: list[MergeAction] = []
    groups: list[tuple[str, str, list[CounterpartyRecord]]] = []
    aliases: list[tuple[int, str, str]] = []

    for (country, slug), members in sorted(buckets.items()):
        if len(members) < 2:
            continue
        canonical = pick_group_canonical(country, members, catalog=catalog)
        groups.append(
            ConsolidationGroup(
                country=country,
                slug=slug,
                members=members,
                canonical=canonical,
            ),
        )
        for member in members:
            if member.id == canonical.id:
                continue
            merges.append(
                MergeAction(
                    canonical_id=canonical.id,
                    merged_id=member.id,
                    reason=f"unificación por clave ({country}, {slug})",
                    canonical_name=canonical.name,
                    merged_name=member.name,
                )
            )
        for member in members:
            aliases.append((canonical.id, member.name, normalize_name(member.name, country=country)))

    dubious: list[tuple[CounterpartyRecord, CounterpartyRecord, str]] = []
    for i, left in enumerate(active):
        for right in active[i + 1 :]:
            left_norm = normalize_name(left.name, country=left.country)
            right_norm = normalize_name(right.name, country=right.country)
            if left.country.upper() != right.country.upper():
                if left_norm and left_norm == right_norm:
                    dubious.append((left, right, "países distintos; no se unen"))
                continue
            if identity_key(left.country, left.name, catalog) == identity_key(
                right.country, right.name, catalog
            ):
                continue
            if left_norm and left_norm == right_norm:
                dubious.append(
                    (left, right, "nombre normalizado igual pero clave distinta; no se unen"),
                )
            elif should_not_merge_example(left, right):
                dubious.append(
                    (left, right, "claves distintas sin equivalencia en aliases.yaml"),
                )

    return ConsolidationPlan(groups=groups, merges=merges, dubious=dubious, aliases_to_add=aliases)


def should_not_merge_example(left: CounterpartyRecord, right: CounterpartyRecord) -> bool:
    """Pares conocidos que no deben fusionarse (p. ej. Monex vs Banco Monex)."""
    a = normalize_name(left.name, country=left.country)
    b = normalize_name(right.name, country=right.country)
    if "monex" in a and "monex" in b and a != b:
        return True
    return False


def merge_pairs_are_idempotent(
    existing_merges: set[tuple[int, int]],
    planned: list[MergeAction],
) -> list[MergeAction]:
    out: list[MergeAction] = []
    for action in planned:
        if (action.merged_id, action.canonical_id) in existing_merges:
            continue
        out.append(action)
    return out