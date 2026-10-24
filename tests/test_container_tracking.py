"""Automated QA Suite for Ocean Cargo & Container Tracking (Exploratory + Boundary)."""

import pytest
from src.container_tracker import ContainerTracker


@pytest.fixture
def tracker():
    t = ContainerTracker()
    t.register_shipment("MSCU1234567", "MSCUBL908172", "INMAA", "NLRTM")
    return t


@pytest.mark.parametrize("raw_id,expected", [
    ("MSCU1234567", "MSCU1234567"),
    (" mscu1234567 ", "MSCU1234567"),
    ("  maeu9988776", "MAEU9988776"),
])
def test_container_id_normalization(raw_id, expected):
    assert ContainerTracker.normalize_container_id(raw_id) == expected


@pytest.mark.parametrize("bad_id", [
    "MSCU123456",     # 10 chars boundary
    "MSCU12345678",   # 12 chars boundary
    "12345678901",    # digits prefix
    "MSC12345678",    # 3 letters + 8 digits
    "MSCU123456A",    # trailing letter
    "",
])
def test_invalid_container_id_boundaries(bad_id):
    with pytest.raises(ValueError, match="INVALID_CONTAINER_ID"):
        ContainerTracker.normalize_container_id(bad_id)


@pytest.mark.parametrize("bad_bl", ["", "SHORT", "<script>alert(1)</script>", "BL-1234-5678"])
def test_invalid_bl_rejected(bad_bl):
    with pytest.raises(ValueError, match="INVALID_BL_NUMBER"):
        ContainerTracker.normalize_bl_number(bad_bl)


def test_forward_milestone_progression_and_customs_clear(tracker):
    tracker.apply_edi_event("evt-1", "MSCU1234567", "LOADED_ON_VESSEL")
    r_hold = tracker.apply_edi_event("evt-2", "MSCU1234567", "DISCHARGED", customs_hold=True)
    assert r_hold["customs_hold"] is True
    r_clr = tracker.apply_edi_event("evt-3", "MSCU1234567", "CUSTOMS_CLEARED")
    assert r_clr["customs_hold"] is False
    assert tracker.shipments["MSCU1234567"]["timeline"] == ["BOOKED", "LOADED_ON_VESSEL", "DISCHARGED", "CUSTOMS_CLEARED"]


def test_out_of_order_milestone_blocked(tracker):
    tracker.apply_edi_event("evt-10", "MSCU1234567", "DISCHARGED")
    with pytest.raises(ValueError, match="OUT_OF_ORDER_MILESTONE"):
        tracker.apply_edi_event("evt-11", "MSCU1234567", "LOADED_ON_VESSEL")


def test_duplicate_edi_webhook_idempotency(tracker):
    r1 = tracker.apply_edi_event("evt-dup", "MSCU1234567", "GATE_IN")
    r2 = tracker.apply_edi_event("evt-dup", "MSCU1234567", "GATE_IN")
    assert r1["applied"] is True
    assert r2["applied"] is False and r2["reason"] == "DUPLICATE_IGNORED"
    assert tracker.shipments["MSCU1234567"]["timeline"].count("GATE_IN") == 1


def test_cross_timezone_utc_transit_hours():
    # Shanghai (UTC+8) 2026-10-01 08:00 -> Chennai (UTC+5:30) 2026-10-10 05:30 = exact 9 days = 216.0h
    hrs = ContainerTracker.calculate_transit_hours("2026-10-01T08:00:00+08:00", "2026-10-10T05:30:00+05:30")
    assert hrs == 216.0


def test_negative_transit_duration_blocked():
    with pytest.raises(ValueError, match="NEGATIVE_TRANSIT_DURATION"):
        ContainerTracker.calculate_transit_hours("2026-10-10T12:00:00+00:00", "2026-10-10T10:00:00+00:00")


@pytest.mark.parametrize("days,expected", [
    (0.0, "ON_TIME"),
    (4.9, "ON_TIME"),
    (5.0, "ON_TIME"),          # Exact 5-day grace boundary
    (5.01, "DEMURRAGE_RISK"),  # Boundary + 0.01 triggers alert
])
def test_demurrage_free_time_boundaries(days, expected):
    assert ContainerTracker.evaluate_demurrage_sla(days) == expected
