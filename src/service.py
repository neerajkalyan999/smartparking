"""Core business service for slot allocation, reservations, billing, and analytics."""

from __future__ import annotations

import math
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from src.database import ParkingDatabase
from src.models import (
    Payment,
    ParkingTicket,
    Reservation,
    ReservationStatus,
    SlotStatus,
    TariffPolicy,
    TicketStatus,
    VehicleType,
)


class ParkingError(ValueError):
    """Domain validation or state-transition error."""


class SmartParkingService:
    """Orchestrates Smart Parking operations backed by SQLite."""

    def __init__(self, db: ParkingDatabase) -> None:
        self.db = db

    def get_tariff(self, vehicle_type: VehicleType) -> TariffPolicy:
        with self.db.connect() as conn:
            row = conn.execute(
                "SELECT * FROM tariffs WHERE vehicle_type = ?",
                (vehicle_type.value,),
            ).fetchone()
        if not row:
            raise ParkingError(f"Unsupported vehicle type: {vehicle_type.value}")
        return TariffPolicy(
            vehicle_type=VehicleType(row["vehicle_type"]),
            hourly_rate=float(row["hourly_rate"]),
            grace_minutes=int(row["grace_minutes"]),
            daily_cap=float(row["daily_cap"]),
        )

    def calculate_fee(
        self,
        vehicle_type: VehicleType,
        entry_time: datetime,
        exit_time: datetime,
    ) -> float:
        """Compute parking fee using grace period, rounded-up hours, and daily cap."""
        if exit_time < entry_time:
            raise ParkingError("Exit time cannot precede entry time.")
        tariff = self.get_tariff(vehicle_type)
        elapsed_minutes = (exit_time - entry_time).total_seconds() / 60.0
        if elapsed_minutes <= tariff.grace_minutes:
            return 0.0
        billable_hours = math.ceil(elapsed_minutes / 60.0)
        raw_fee = billable_hours * tariff.hourly_rate
        return round(min(raw_fee, tariff.daily_cap), 2)

    def check_in(
        self,
        plate_number: str,
        vehicle_type: VehicleType | str,
        owner_name: str,
        phone: str = "",
        entry_time: Optional[datetime] = None,
    ) -> ParkingTicket:
        """Allocate an optimal slot (or claim an existing reservation) and issue a ticket."""
        plate = plate_number.strip().upper()
        if not plate or not owner_name.strip():
            raise ParkingError("Plate number and owner name are required.")
        vtype = VehicleType(vehicle_type)
        now = (entry_time or datetime.now()).replace(microsecond=0)

        with self.db.connect() as conn:
            active = conn.execute(
                "SELECT ticket_id FROM parking_tickets WHERE plate_number = ? AND status = 'ACTIVE'",
                (plate,),
            ).fetchone()
            if active:
                raise ParkingError(f"Vehicle {plate} already has active ticket {active['ticket_id']}.")

            # Check if the vehicle has a confirmed reservation
            res = conn.execute(
                """
                SELECT * FROM reservations
                WHERE plate_number = ? AND status = 'CONFIRMED'
                ORDER BY start_time ASC LIMIT 1
                """,
                (plate,),
            ).fetchone()

            if res:
                slot_id = res["slot_id"]
                conn.execute(
                    "UPDATE reservations SET status = ? WHERE reservation_id = ?",
                    (ReservationStatus.CHECKED_IN.value, res["reservation_id"]),
                )
            else:
                slot = conn.execute(
                    """
                    SELECT slot_id FROM parking_slots
                    WHERE supported_type = ? AND status = 'AVAILABLE'
                    ORDER BY floor ASC, slot_id ASC LIMIT 1
                    """,
                    (vtype.value,),
                ).fetchone()
                if not slot:
                    raise ParkingError(f"No available parking slots for {vtype.value}.")
                slot_id = slot["slot_id"]

            conn.execute(
                "INSERT OR REPLACE INTO vehicles (plate_number, vehicle_type, owner_name, phone) VALUES (?, ?, ?, ?)",
                (plate, vtype.value, owner_name.strip(), phone.strip()),
            )
            conn.execute(
                "UPDATE parking_slots SET status = ? WHERE slot_id = ?",
                (SlotStatus.OCCUPIED.value, slot_id),
            )

            ticket_id = f"TKT-{uuid.uuid4().hex[:6].upper()}"
            conn.execute(
                """
                INSERT INTO parking_tickets
                (ticket_id, plate_number, vehicle_type, slot_id, entry_time, amount_due, status)
                VALUES (?, ?, ?, ?, ?, 0.0, ?)
                """,
                (ticket_id, plate, vtype.value, slot_id, now.isoformat(), TicketStatus.ACTIVE.value),
            )

        return ParkingTicket(
            ticket_id=ticket_id,
            plate_number=plate,
            vehicle_type=vtype,
            slot_id=slot_id,
            entry_time=now.isoformat(),
            status=TicketStatus.ACTIVE,
        )

    def check_out(
        self,
        ticket_id: str,
        payment_method: str = "CARD",
        exit_time: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Close an active ticket, record payment, and release the parking slot."""
        now = (exit_time or datetime.now()).replace(microsecond=0)
        with self.db.connect() as conn:
            row = conn.execute(
                "SELECT * FROM parking_tickets WHERE ticket_id = ?",
                (ticket_id.strip().upper(),),
            ).fetchone()
            if not row:
                raise ParkingError(f"Ticket {ticket_id} not found.")
            if row["status"] != TicketStatus.ACTIVE.value:
                raise ParkingError(f"Ticket {ticket_id} is already {row['status']}.")

            entry_dt = datetime.fromisoformat(row["entry_time"])
            vtype = VehicleType(row["vehicle_type"])
            fee = self.calculate_fee(vtype, entry_dt, now)

            payment_id = f"PAY-{uuid.uuid4().hex[:6].upper()}"
            conn.execute(
                """
                UPDATE parking_tickets
                SET exit_time = ?, amount_due = ?, status = ?
                WHERE ticket_id = ?
                """,
                (now.isoformat(), fee, TicketStatus.PAID.value, row["ticket_id"]),
            )
            conn.execute(
                "UPDATE parking_slots SET status = ? WHERE slot_id = ?",
                (SlotStatus.AVAILABLE.value, row["slot_id"]),
            )
            conn.execute(
                "INSERT INTO payments (payment_id, ticket_id, amount, method, paid_at) VALUES (?, ?, ?, ?, ?)",
                (payment_id, row["ticket_id"], fee, payment_method.upper(), now.isoformat()),
            )

        return {
            "ticket_id": row["ticket_id"],
            "plate_number": row["plate_number"],
            "slot_id": row["slot_id"],
            "entry_time": row["entry_time"],
            "exit_time": now.isoformat(),
            "amount_paid": fee,
            "payment_id": payment_id,
            "payment_method": payment_method.upper(),
        }

    def create_reservation(
        self,
        plate_number: str,
        vehicle_type: VehicleType | str,
        owner_name: str,
        duration_hours: int = 3,
        start_time: Optional[datetime] = None,
    ) -> Reservation:
        """Reserve an available slot ahead of arrival."""
        plate = plate_number.strip().upper()
        if not plate or not owner_name.strip():
            raise ParkingError("Plate number and owner name are required.")
        if duration_hours < 1 or duration_hours > 24:
            raise ParkingError("Reservation duration must be between 1 and 24 hours.")
        vtype = VehicleType(vehicle_type)
        start = (start_time or datetime.now() + timedelta(minutes=30)).replace(microsecond=0)
        end = start + timedelta(hours=duration_hours)

        with self.db.connect() as conn:
            existing = conn.execute(
                "SELECT reservation_id FROM reservations WHERE plate_number = ? AND status = 'CONFIRMED'",
                (plate,),
            ).fetchone()
            if existing:
                raise ParkingError(f"Vehicle {plate} already has active reservation {existing['reservation_id']}.")

            slot = conn.execute(
                """
                SELECT slot_id FROM parking_slots
                WHERE supported_type = ? AND status = 'AVAILABLE'
                ORDER BY floor ASC, slot_id ASC LIMIT 1
                """,
                (vtype.value,),
            ).fetchone()
            if not slot:
                raise ParkingError(f"No available slot to reserve for {vtype.value}.")

            res_id = f"RES-{uuid.uuid4().hex[:5].upper()}"
            conn.execute(
                "UPDATE parking_slots SET status = ? WHERE slot_id = ?",
                (SlotStatus.RESERVED.value, slot["slot_id"]),
            )
            conn.execute(
                """
                INSERT INTO reservations
                (reservation_id, plate_number, vehicle_type, slot_id, owner_name, start_time, end_time, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (res_id, plate, vtype.value, slot["slot_id"], owner_name.strip(), start.isoformat(), end.isoformat(), ReservationStatus.CONFIRMED.value),
            )

        return Reservation(
            reservation_id=res_id,
            plate_number=plate,
            vehicle_type=vtype,
            slot_id=slot["slot_id"],
            owner_name=owner_name.strip(),
            start_time=start.isoformat(),
            end_time=end.isoformat(),
            status=ReservationStatus.CONFIRMED,
        )

    def cancel_reservation(self, reservation_id: str) -> None:
        with self.db.connect() as conn:
            row = conn.execute(
                "SELECT * FROM reservations WHERE reservation_id = ?",
                (reservation_id.strip().upper(),),
            ).fetchone()
            if not row:
                raise ParkingError(f"Reservation {reservation_id} not found.")
            if row["status"] != ReservationStatus.CONFIRMED.value:
                raise ParkingError(f"Cannot cancel reservation in status {row['status']}.")
            conn.execute(
                "UPDATE reservations SET status = ? WHERE reservation_id = ?",
                (ReservationStatus.CANCELLED.value, row["reservation_id"]),
            )
            conn.execute(
                "UPDATE parking_slots SET status = ? WHERE slot_id = ?",
                (SlotStatus.AVAILABLE.value, row["slot_id"]),
            )

    def set_slot_maintenance(self, slot_id: str, maintenance: bool) -> None:
        with self.db.connect() as conn:
            row = conn.execute(
                "SELECT * FROM parking_slots WHERE slot_id = ?",
                (slot_id.strip().upper(),),
            ).fetchone()
            if not row:
                raise ParkingError(f"Slot {slot_id} not found.")
            if row["status"] in (SlotStatus.OCCUPIED.value, SlotStatus.RESERVED.value):
                raise ParkingError(f"Slot {slot_id} is currently {row['status']} and cannot enter maintenance.")
            new_status = SlotStatus.MAINTENANCE.value if maintenance else SlotStatus.AVAILABLE.value
            conn.execute(
                "UPDATE parking_slots SET status = ? WHERE slot_id = ?",
                (new_status, row["slot_id"]),
            )

    def get_dashboard_state(self) -> Dict[str, Any]:
        """Return aggregated metrics, slots, active tickets, reservations, tariffs, and payments."""
        with self.db.connect() as conn:
            slots = [dict(r) for r in conn.execute("SELECT * FROM parking_slots ORDER BY floor, slot_id").fetchall()]
            tickets = [dict(r) for r in conn.execute("SELECT * FROM parking_tickets ORDER BY entry_time DESC").fetchall()]
            reservations = [dict(r) for r in conn.execute("SELECT * FROM reservations ORDER BY start_time DESC").fetchall()]
            payments = [dict(r) for r in conn.execute("SELECT * FROM payments ORDER BY paid_at DESC").fetchall()]
            tariffs = [dict(r) for r in conn.execute("SELECT * FROM tariffs ORDER BY hourly_rate ASC").fetchall()]

        now = datetime.now().replace(microsecond=0)
        for t in tickets:
            if t["status"] == TicketStatus.ACTIVE.value:
                t["estimated_fee"] = self.calculate_fee(
                    VehicleType(t["vehicle_type"]),
                    datetime.fromisoformat(t["entry_time"]),
                    now,
                )
            else:
                t["estimated_fee"] = float(t["amount_due"])

        counts = {s.value: 0 for s in SlotStatus}
        for s in slots:
            counts[s["status"]] = counts.get(s["status"], 0) + 1

        total_revenue = round(sum(float(p["amount"]) for p in payments), 2)
        total_slots = len(slots)
        occupancy_pct = round(((counts["OCCUPIED"] + counts["RESERVED"]) / total_slots) * 100, 1) if total_slots else 0.0

        return {
            "metrics": {
                "total_slots": total_slots,
                "available": counts["AVAILABLE"],
                "occupied": counts["OCCUPIED"],
                "reserved": counts["RESERVED"],
                "maintenance": counts["MAINTENANCE"],
                "occupancy_pct": occupancy_pct,
                "total_revenue": total_revenue,
                "active_tickets": sum(1 for t in tickets if t["status"] == "ACTIVE"),
            },
            "slots": slots,
            "tickets": tickets,
            "reservations": reservations,
            "payments": payments,
            "tariffs": tariffs,
        }
