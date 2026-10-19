"""Ocean Cargo & Container Tracking Engine under test (MSC Shipping Domain)."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
import re

MILESTONE_ORDER = {
    "BOOKED": 1,
    "GATE_IN": 2,
    "LOADED_ON_VESSEL": 3,
    "TRANSSHIPMENT": 4,
    "DISCHARGED": 5,
    "CUSTOMS_CLEARED": 6,
    "DELIVERED": 7,
}

ISO_CONTAINER_RE = re.compile(r"^[A-Z]{4}[0-9]{7}$")
BL_NUMBER_RE = re.compile(r"^[A-Z0-9]{8,16}$")


@dataclass
class ContainerTracker:
    shipments: dict[str, dict] = field(default_factory=dict)
    processed_events: set[str] = field(default_factory=set)

    @staticmethod
    def normalize_container_id(raw_id: str) -> str:
        clean = (raw_id or "").strip().upper()
        if not ISO_CONTAINER_RE.match(clean):
            raise ValueError("INVALID_CONTAINER_ID")
        return clean

    @staticmethod
    def normalize_bl_number(raw_bl: str) -> str:
        clean = (raw_bl or "").strip().upper()
        if not BL_NUMBER_RE.match(clean):
            raise ValueError("INVALID_BL_NUMBER")
        return clean

    def register_shipment(self, container_id: str, bl_number: str, origin_port: str, dest_port: str) -> dict:
        cid = self.normalize_container_id(container_id)
        bl = self.normalize_bl_number(bl_number)
        record = {
            "container_id": cid,
            "bl_number": bl,
            "origin_port": origin_port,
            "dest_port": dest_port,
            "status": "BOOKED",
            "customs_hold": False,
            "timeline": ["BOOKED"],
        }
        self.shipments[cid] = record
        return record

    def apply_edi_event(self, event_id: str, container_id: str, new_status: str, customs_hold: bool | None = None) -> dict:
        if event_id in self.processed_events:
            return {"applied": False, "reason": "DUPLICATE_IGNORED", "status": self.shipments[self.normalize_container_id(container_id)]["status"]}

        cid = self.normalize_container_id(container_id)
        if cid not in self.shipments:
            raise KeyError("CONTAINER_NOT_FOUND")
        if new_status not in MILESTONE_ORDER:
            raise ValueError("UNKNOWN_MILESTONE")

        ship = self.shipments[cid]
        if MILESTONE_ORDER[new_status] < MILESTONE_ORDER[ship["status"]]:
            raise ValueError("OUT_OF_ORDER_MILESTONE")

        ship["status"] = new_status
        if new_status == "CUSTOMS_CLEARED":
            ship["customs_hold"] = False
        elif customs_hold is not None:
            ship["customs_hold"] = customs_hold

        if ship["timeline"][-1] != new_status:
            ship["timeline"].append(new_status)
        self.processed_events.add(event_id)
        return {"applied": True, "status": new_status, "customs_hold": ship["customs_hold"]}

    @staticmethod
    def calculate_transit_hours(dep_iso: str, arr_iso: str) -> float:
        dep_utc = datetime.fromisoformat(dep_iso).astimezone(timezone.utc)
        arr_utc = datetime.fromisoformat(arr_iso).astimezone(timezone.utc)
        hours = round((arr_utc - dep_utc).total_seconds() / 3600.0, 2)
        if hours < 0:
            raise ValueError("NEGATIVE_TRANSIT_DURATION")
        return hours

    @staticmethod
    def evaluate_demurrage_sla(days_since_discharge: float, free_days: float = 5.0) -> str:
        if days_since_discharge < 0:
            raise ValueError("INVALID_DURATION")
        return "DEMURRAGE_RISK" if days_since_discharge > free_days else "ON_TIME"
