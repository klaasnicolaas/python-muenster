"""Models for the municipal parking guidance system in Münster."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any
from zoneinfo import ZoneInfo


def _count(value: object) -> int | None:
    """Keep unknown counts separate from zero."""
    return int(str(value)) if str(value).isdecimal() else None


def _refresh(value: str | None) -> datetime | None:
    """Convert unambiguous local refresh times to UTC."""
    if not value:
        return None
    local = datetime.fromisoformat(value)
    if local.tzinfo is None:
        local = local.replace(tzinfo=ZoneInfo("Europe/Berlin"))
        if local.utcoffset() != local.replace(fold=1).utcoffset():
            return None
    return local.astimezone(UTC)


@dataclass
class Garage:
    """Parking facility with the original layer ID and WGS84 display point."""

    garage_id: str
    name: str
    status: str | None
    parking_type: str
    free_space: int | None
    total_capacity: int | None
    url: str | None
    longitude: float
    latitude: float
    updated_at: datetime | None
    ref_name: str | None

    @property
    def availability_pct(self) -> float | None:
        """Calculate availability only for consistent counts."""
        if (
            not self.total_capacity
            or self.free_space is None
            or self.free_space > self.total_capacity
        ):
            return None
        return round(self.free_space / self.total_capacity * 100, 1)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Garage:
        """Parse one feature from the municipal parking layer."""
        attr = data["attributes"]
        geo = data["geometry"]
        identity = attr["OBJECTID"]
        if type(identity) is not int or identity <= 0:
            msg = "Invalid parking facility ID"
            raise ValueError(msg)
        return cls(
            garage_id=str(identity),
            name=attr["name"],
            status=attr.get("status"),
            parking_type=attr["type_"],
            free_space=_count(attr.get("parking_free")),
            total_capacity=_count(attr.get("parking_total")),
            url=attr.get("operator_website"),
            longitude=float(geo["x"]),
            latitude=float(geo["y"]),
            updated_at=_refresh(attr.get("last_refresh")),
            ref_name=attr.get("ref_name"),
        )
