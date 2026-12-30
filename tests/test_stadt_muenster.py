"""Tests for the municipal parking layer."""

import json
from unittest.mock import patch

import pytest

from muenster import ODPMuensterError, StadtMuenster

from . import load_fixtures


@pytest.mark.parametrize(
    "change",
    [
        {"exceededTransferLimit": True},
        {"error": {"code": 400}},
        {"spatialReference": {"wkid": 25832}},
        {"features": []},
        {"features": [{}]},
    ],
)
async def test_invalid_layer(
    stadt_muenster_client: StadtMuenster, change: dict
) -> None:
    """Never return a partial or misprojected publication."""
    data = json.loads(load_fixtures("garages.json"))
    with (
        patch.object(stadt_muenster_client, "_request", return_value=data | change),
        pytest.raises(ODPMuensterError),
    ):
        await stadt_muenster_client.garages()


@pytest.mark.parametrize("identity", [13, None, True, 0])
async def test_invalid_ids(
    stadt_muenster_client: StadtMuenster, identity: int | None
) -> None:
    """Require unique original IDs."""
    data = json.loads(load_fixtures("garages.json"))
    data["features"][1]["attributes"]["OBJECTID"] = identity
    with (
        patch.object(stadt_muenster_client, "_request", return_value=data),
        pytest.raises(ODPMuensterError),
    ):
        await stadt_muenster_client.garages()
