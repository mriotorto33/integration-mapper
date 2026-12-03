"""Tests del repositorio integration_guides (sin PostgreSQL)."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from app.integration.integration_guides_repository import (
    MissingDiscoveryError,
    guide_content_hash,
    insert_integration_guide,
    resolve_latest_api_channel_version_id,
)


def test_guide_content_hash_stable() -> None:
    h1 = guide_content_hash("# guía", "print(1)")
    h2 = guide_content_hash("# guía", "print(1)")
    h3 = guide_content_hash("# guía", "print(2)")
    assert h1 == h2
    assert h1 != h3


def test_resolve_channel_raises_without_discovery() -> None:
    fake_conn = MagicMock()
    fake_cur = MagicMock()
    fake_cur.fetchone.return_value = None
    fake_conn.cursor.return_value.__enter__.return_value = fake_cur
    fake_conn.__enter__.return_value = fake_conn

    with patch("app.integration.integration_guides_repository.connection", return_value=fake_conn):
        with pytest.raises(MissingDiscoveryError) as exc:
            resolve_latest_api_channel_version_id("mx-fintoc-movements-v1")
    assert "relevamiento de descubrimiento" in str(exc.value)


def test_insert_uses_flow_markdown_columns() -> None:
    with (
        patch(
            "app.integration.integration_guides_repository.resolve_latest_api_channel_version_id",
            return_value=42,
        ),
        patch(
            "app.integration.integration_guides_repository.guide_hash_exists",
            return_value=False,
        ),
    ):
        fake_conn = MagicMock()
        fake_cur = MagicMock()
        fake_cur.fetchone.return_value = {"id": 7}
        fake_conn.cursor.return_value.__enter__.return_value = fake_cur
        fake_conn.__enter__.return_value = fake_conn
        with patch("app.integration.integration_guides_repository.connection", return_value=fake_conn):
            row_id = insert_integration_guide(
                source_id="mx-fintoc-movements-v1",
                spec_version=1,
                slug="fintoc",
                guide_markdown="# doc",
                client_python="pass",
            )
    assert row_id == 7
    sql = fake_cur.execute.call_args[0][0]
    assert "flow_markdown" in sql
    assert "channel_version_id" in sql
    params = fake_cur.execute.call_args[0][1]
    assert params[0] == 42
    assert params[1] == "# doc"
    assert params[2] == "pass"