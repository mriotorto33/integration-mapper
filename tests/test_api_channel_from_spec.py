"""Registro de canal API desde especificación (offline, mocks)."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from app.discovery.models import SourceEntry
from app.discovery.repository import CounterpartyNotFoundError, resolve_existing_counterparty_id
from app.integration.api_channel_from_spec import (
    _ensure_api_channel,
    persist_api_spec_and_channel,
)
from app.integration.api_spec_validate import validate_api_spec_draft
from app.integration.api_spec_extract import draft_from_fixture
from tests.test_api_spec_fintoc import FINTOC_URL, SOURCE_ID

FIXTURES = __import__("pathlib").Path(__file__).resolve().parent / "fixtures" / "integration"


def _fintoc_source() -> SourceEntry:
    return SourceEntry.model_validate(
        {
            "id": SOURCE_ID,
            "country": "MX",
            "kind": "evidence",
            "url": FINTOC_URL,
            "counterparty": "Fintoc",
            "channel_type": "api",
            "notes": "test",
        }
    )


def _fintoc_spec():
    draft = draft_from_fixture((FIXTURES / f"{SOURCE_ID}.json").read_text(encoding="utf-8"))
    page = (FIXTURES / f"{SOURCE_ID}.txt").read_text(encoding="utf-8")
    return validate_api_spec_draft(
        draft,
        pages={FINTOC_URL: page},
        source_ids=[SOURCE_ID],
        source_urls=[FINTOC_URL],
    )


def test_resolve_fintoc_via_alias() -> None:
    with (
        patch("app.discovery.repository.find_counterparty_by_slug", return_value=None),
        patch("app.discovery.repository.find_counterparty_by_alias", return_value=99),
        patch("app.discovery.repository.load_alias_catalog") as cat,
    ):
        cat.return_value.find_group.return_value = None
        cp_id = resolve_existing_counterparty_id(country="MX", name="Fintoc")
    assert cp_id == 99


def test_resolve_fails_clear_if_missing() -> None:
    with (
        patch("app.discovery.repository.find_counterparty_by_slug", return_value=None),
        patch("app.discovery.repository.find_counterparty_by_alias", return_value=None),
        patch("app.discovery.repository.load_alias_catalog") as cat,
    ):
        cat.return_value.find_group.return_value = None
        with pytest.raises(CounterpartyNotFoundError, match="relevamiento de descubrimiento"):
            resolve_existing_counterparty_id(country="MX", name="Inexistente SA")


def test_channel_created_once_idempotent() -> None:
    source = _fintoc_source()
    spec = _fintoc_spec()
    cur = MagicMock()
    fetchone_seq = [None, {"id": 7}, {"id": 22}, {"id": 33}]
    cur.fetchone.side_effect = fetchone_seq

    created, ch_id = _ensure_api_channel(
        cur,
        counterparty_id=5,
        channel_type="api",
        source=source,
        spec=spec,
        source_url=source.url,
    )
    assert created is True
    assert ch_id == 22

    cur.fetchone.side_effect = [{"id": 22}]
    created2, ch_id2 = _ensure_api_channel(
        cur,
        counterparty_id=5,
        channel_type="api",
        source=source,
        spec=spec,
        source_url=source.url,
    )
    assert created2 is False
    assert ch_id2 == 22
    insert_channel_calls = [c for c in cur.execute.call_args_list if "INSERT INTO channels" in c[0][0]]
    assert len(insert_channel_calls) == 1


def test_persist_transaction_commits_once() -> None:
    source = _fintoc_source()
    spec = _fintoc_spec()
    fake_conn = MagicMock()
    fake_cur = MagicMock()
    fake_cur.fetchone.side_effect = [
        None,
        {"max_version": 0},
        {"id": 1},
        None,
        {"id": 7},
        {"id": 8},
        {"id": 9},
    ]
    fake_conn.cursor.return_value.__enter__.return_value = fake_cur
    fake_conn.__enter__.return_value = fake_conn

    with (
        patch("app.integration.api_channel_from_spec.connection", return_value=fake_conn),
        patch(
            "app.integration.api_channel_from_spec.resolve_existing_counterparty_id",
            return_value=5,
        ),
    ):
        result = persist_api_spec_and_channel(
            source=source,
            source_id=SOURCE_ID,
            source_url=source.url,
            spec=spec,
        )
    fake_conn.commit.assert_called_once()
    assert result.spec_inserted is True
    assert result.channel_created is True
    assert result.channel_id == 8