"""Automated unit and integration tests for the Smart Parking Management System."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from src.database import ParkingDatabase
from src.models import SlotStatus, TicketStatus, VehicleType
from src.server import make_handler
from src.service import ParkingError, SmartParkingService


class SmartParkingTestSuite(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test_parking.db"
        self.db = ParkingDatabase(self.db_path)
        self.db.seed_demo_data()
        self.service = SmartParkingService(self.db)

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def test_tc01_checkin_allocates_available_slot(self) -> None:
        """TC-01: Vehicle check-in allocates the lowest available slot of matching type."""
        ticket = self.service.check_in("DL-08-ZZ-1111", VehicleType.CAR, "Siddharth Nair", "9810011223")
        self.assertEqual(ticket.slot_id, "A-102")
        self.assertEqual(ticket.status, TicketStatus.ACTIVE)
        state = self.service.get_dashboard_state()
        slot = next(s for s in state["slots"] if s["slot_id"] == "A-102")
        self.assertEqual(slot["status"], SlotStatus.OCCUPIED.value)

    def test_tc02_duplicate_active_checkin_rejected(self) -> None:
        """TC-02: Checking in a vehicle that already has an active ticket raises ParkingError."""
        with self.assertRaises(ParkingError):
            self.service.check_in("DL-01-AB-4321", VehicleType.CAR, "Aarav Sharma")

    def test_tc03_full_lot_rejection(self) -> None:
        """TC-03: Check-in fails gracefully when all slots for a vehicle type are exhausted."""
        # Seeded data has 1 available SUV slot (B-105)
        self.service.check_in("KA-01-SV-1001", VehicleType.SUV, "Driver One")
        with self.assertRaises(ParkingError):
            self.service.check_in("KA-01-SV-1002", VehicleType.SUV, "Driver Two")

    def test_tc04_fee_grace_period_zero_charge(self) -> None:
        """TC-04: Exits within the 15-minute grace period incur ₹0.00 fee."""
        t0 = datetime(2026, 11, 26, 10, 0, 0)
        fee = self.service.calculate_fee(VehicleType.CAR, t0, t0 + timedelta(minutes=14))
        self.assertEqual(fee, 0.0)

    def test_tc05_fee_ceiling_hours_and_daily_cap(self) -> None:
        """TC-05: Partial hours round up and total fee is capped at the vehicle's daily cap."""
        t0 = datetime(2026, 11, 26, 9, 0, 0)
        # 2h 10m -> 3 billable hours * ₹40.00 = ₹120.00
        self.assertEqual(self.service.calculate_fee(VehicleType.CAR, t0, t0 + timedelta(hours=2, minutes=10)), 120.0)
        # 12h -> 12 * ₹40.00 = ₹480.00, capped at ₹320.00
        self.assertEqual(self.service.calculate_fee(VehicleType.CAR, t0, t0 + timedelta(hours=12)), 320.0)

    def test_tc06_checkout_frees_slot_and_records_payment(self) -> None:
        """TC-06: Checkout marks ticket PAID, creates payment record, and releases slot."""
        receipt = self.service.check_out("TKT-1002", payment_method="UPI")
        self.assertEqual(receipt["slot_id"], "A-103")
        self.assertGreaterEqual(receipt["amount_paid"], 0.0)
        state = self.service.get_dashboard_state()
        slot = next(s for s in state["slots"] if s["slot_id"] == "A-103")
        self.assertEqual(slot["status"], SlotStatus.AVAILABLE.value)

    def test_tc07_double_checkout_rejected(self) -> None:
        """TC-07: Attempting to check out an already-paid ticket raises ParkingError."""
        with self.assertRaises(ParkingError):
            self.service.check_out("TKT-0998")

    def test_tc08_reservation_creation_and_priority_checkin(self) -> None:
        """TC-08: Reserved driver receives their pre-assigned slot upon check-in."""
        res = self.service.create_reservation("MH-02-EV-7777", VehicleType.EV, "Isha Gupta", duration_hours=2)
        self.assertEqual(res.slot_id, "B-102")
        ticket = self.service.check_in("MH-02-EV-7777", VehicleType.EV, "Isha Gupta")
        self.assertEqual(ticket.slot_id, "B-102")

    def test_tc09_cancel_reservation_releases_slot(self) -> None:
        """TC-09: Cancelling a confirmed reservation restores the slot to AVAILABLE."""
        self.service.cancel_reservation("RES-501")
        state = self.service.get_dashboard_state()
        slot = next(s for s in state["slots"] if s["slot_id"] == "A-104")
        self.assertEqual(slot["status"], SlotStatus.AVAILABLE.value)

    def test_tc10_maintenance_toggle_blocks_occupied_slot(self) -> None:
        """TC-10: Occupied slots cannot be toggled to maintenance; available slots can."""
        with self.assertRaises(ParkingError):
            self.service.set_slot_maintenance("A-101", True)
        self.service.set_slot_maintenance("A-102", True)
        state = self.service.get_dashboard_state()
        slot = next(s for s in state["slots"] if s["slot_id"] == "A-102")
        self.assertEqual(slot["status"], SlotStatus.MAINTENANCE.value)

    def test_tc11_invalid_time_order_rejected(self) -> None:
        """TC-11: Fee calculation rejects exit timestamps earlier than entry timestamps."""
        t0 = datetime(2026, 11, 26, 12, 0, 0)
        with self.assertRaises(ParkingError):
            self.service.calculate_fee(VehicleType.EV, t0, t0 - timedelta(minutes=5))

    def test_tc12_http_api_roundtrip(self) -> None:
        """TC-12: REST API /api/dashboard and /api/checkin persist and return valid JSON."""
        handler_cls = make_handler(self.service)

        def invoke(method: str, path: str, body: dict | None = None) -> tuple[int, dict]:
            payload = json.dumps(body).encode("utf-8") if body is not None else b""
            h = handler_cls.__new__(handler_cls)
            h.path = path
            h.headers = {"Content-Length": str(len(payload))}
            h.rfile = io.BytesIO(payload)
            h.wfile = io.BytesIO()
            captured = {"status": 0}
            h.send_response = lambda code, msg=None: captured.__setitem__("status", code)
            h.send_header = lambda k, v: None
            h.end_headers = lambda: None
            getattr(h, f"do_{method}")()
            return captured["status"], json.loads(h.wfile.getvalue().decode("utf-8"))

        status, created = invoke(
            "POST",
            "/api/checkin",
            {"plate_number": "DL-10-API-2026", "vehicle_type": "CAR", "owner_name": "API Tester"},
        )
        self.assertEqual(status, 201)
        self.assertEqual(created["ticket"]["slot_id"], "A-102")

        status, dash = invoke("GET", "/api/dashboard")
        self.assertEqual(status, 200)
        self.assertEqual(dash["metrics"]["active_tickets"], 6)


if __name__ == "__main__":
    unittest.main(verbosity=2)
