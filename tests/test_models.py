"""Test the models."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from aresponses import ResponsesMockServer
from syrupy.assertion import SnapshotAssertion

from muenster import Garage

from . import load_fixtures

if TYPE_CHECKING:
    from muenster import StadtMuenster


async def test_all_garages(
    aresponses: ResponsesMockServer,
    snapshot: SnapshotAssertion,
    stadt_muenster_client: StadtMuenster,
) -> None:
    """Test all garages function."""
    aresponses.add(
        "portal66.stadt-muenster.de",
        "/ags/rest/services/66_PLS/PLS/FeatureServer/0/query",  # codespell:ignore ags
        "GET",
        aresponses.Response(
            status=200,
            headers={"Content-Type": "application/json"},
            text=load_fixtures("garages.json"),
        ),
    )
    spaces: list[Garage] = await stadt_muenster_client.garages()
    assert spaces == snapshot
    assert spaces[0].availability_pct == 4.0
    assert spaces[1].availability_pct is None


def test_unknown_refresh_and_inconsistent_counts() -> None:
    """A missing refresh is not a measurement and excess counts are not a percentage."""
    row = json.loads(load_fixtures("garages.json"))["features"][0]
    row["attributes"].update(last_refresh=None, parking_free="301")
    garage = Garage.from_dict(row)
    assert garage.updated_at is None
    assert garage.availability_pct is None


def test_refresh_with_explicit_offset() -> None:
    """Respect the supplied offset even during the repeated hour in Berlin."""
    row = json.loads(load_fixtures("garages.json"))["features"][0]
    row["attributes"]["last_refresh"] = "2026-10-25T02:30:00+01:00"
    assert Garage.from_dict(row).updated_at == datetime(2026, 10, 25, 1, 30, tzinfo=UTC)
