"""SQLite persistence layer and initial seed data for Smart Parking."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterator

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS tariffs (
    vehicle_type TEXT PRIMARY KEY,
    hourly_rate REAL NOT NULL,
    grace_minutes INTEGER NOT NULL DEFAULT 15,
    daily_cap REAL NOT NULL DEFAULT 400.0
);

CREATE TABLE IF NOT EXISTS parking_slots (
    slot_id TEXT PRIMARY KEY,
    zone TEXT NOT NULL,
    floor INTEGER NOT NULL,
    supported_type TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'AVAILABLE',
    has_ev_charger INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS vehicles (
    plate_number TEXT PRIMARY KEY,
    vehicle_type TEXT NOT NULL,
    owner_name TEXT NOT NULL,
    phone TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS parking_tickets (
    ticket_id TEXT PRIMARY KEY,
    plate_number TEXT NOT NULL,
    vehicle_type TEXT NOT NULL,
    slot_id TEXT NOT NULL,
    entry_time TEXT NOT NULL,
    exit_time TEXT,
    amount_due REAL NOT NULL DEFAULT 0.0,
    status TEXT NOT NULL DEFAULT 'ACTIVE',
    FOREIGN KEY (slot_id) REFERENCES parking_slots(slot_id)
);

CREATE TABLE IF NOT EXISTS reservations (
    reservation_id TEXT PRIMARY KEY,
    plate_number TEXT NOT NULL,
    vehicle_type TEXT NOT NULL,
    slot_id TEXT NOT NULL,
    owner_name TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'CONFIRMED',
    FOREIGN KEY (slot_id) REFERENCES parking_slots(slot_id)
);

CREATE TABLE IF NOT EXISTS payments (
    payment_id TEXT PRIMARY KEY,
    ticket_id TEXT NOT NULL,
    amount REAL NOT NULL,
    method TEXT NOT NULL,
    paid_at TEXT NOT NULL,
    FOREIGN KEY (ticket_id) REFERENCES parking_tickets(ticket_id)
);
"""


class ParkingDatabase:
    """Manages SQLite connections, schema initialization, and sample seeding."""

    def __init__(self, db_path: str | Path = "smart_parking.db") -> None:
        self.db_path = str(db_path)
        self.initialize()

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self) -> None:
        with self.connect() as conn:
            conn.executescript(SCHEMA_SQL)
            self._seed_tariffs(conn)

    def _seed_tariffs(self, conn: sqlite3.Connection) -> None:
        tariffs = [
            ("MOTORCYCLE", 20.00, 15, 160.00),
            ("CAR", 40.00, 15, 320.00),
            ("SUV", 55.00, 15, 440.00),
            ("EV", 60.00, 15, 480.00),
        ]
        conn.executemany(
            """
            INSERT OR IGNORE INTO tariffs (vehicle_type, hourly_rate, grace_minutes, daily_cap)
            VALUES (?, ?, ?, ?)
            """,
            tariffs,
        )

    def seed_demo_data(self) -> None:
        """Populate realistic slots, active tickets, reservations, and payments if empty."""
        with self.connect() as conn:
            existing = conn.execute("SELECT COUNT(*) FROM parking_slots").fetchone()[0]
            if existing > 0:
                return

            slots = [
                # Floor 1 - Zone A (Cars)
                ("A-101", "Zone A", 1, "CAR", "OCCUPIED", 0),
                ("A-102", "Zone A", 1, "CAR", "AVAILABLE", 0),
                ("A-103", "Zone A", 1, "CAR", "OCCUPIED", 0),
                ("A-104", "Zone A", 1, "CAR", "RESERVED", 0),
                ("A-105", "Zone A", 1, "CAR", "AVAILABLE", 0),
                ("A-106", "Zone A", 1, "CAR", "AVAILABLE", 0),
                # Floor 1 - Zone B (EV & SUV)
                ("B-101", "Zone B", 1, "EV", "OCCUPIED", 1),
                ("B-102", "Zone B", 1, "EV", "AVAILABLE", 1),
                ("B-103", "Zone B", 1, "EV", "RESERVED", 1),
                ("B-104", "Zone B", 1, "SUV", "OCCUPIED", 0),
                ("B-105", "Zone B", 1, "SUV", "AVAILABLE", 0),
                ("B-106", "Zone B", 1, "SUV", "MAINTENANCE", 0),
                # Floor 2 - Zone C (Motorcycles & Overflow Cars)
                ("C-201", "Zone C", 2, "MOTORCYCLE", "OCCUPIED", 0),
                ("C-202", "Zone C", 2, "MOTORCYCLE", "AVAILABLE", 0),
                ("C-203", "Zone C", 2, "MOTORCYCLE", "AVAILABLE", 0),
                ("C-204", "Zone C", 2, "MOTORCYCLE", "AVAILABLE", 0),
                ("C-205", "Zone C", 2, "CAR", "AVAILABLE", 0),
                ("C-206", "Zone C", 2, "CAR", "AVAILABLE", 0),
            ]
            conn.executemany(
                """
                INSERT INTO parking_slots (slot_id, zone, floor, supported_type, status, has_ev_charger)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                slots,
            )

            now = datetime.now().replace(microsecond=0)
            vehicles = [
                ("DL-01-AB-4321", "CAR", "Aarav Sharma", "9876543210"),
                ("KA-05-MN-7789", "CAR", "Priya Verma", "9811223344"),
                ("MH-12-EV-9001", "EV", "Rohan Mehta", "9820112233"),
                ("UP-16-XY-5540", "SUV", "Neha Kapoor", "9910445566"),
                ("HR-26-MC-1024", "MOTORCYCLE", "Kabir Singh", "9711889900"),
                ("DL-09-RS-8812", "CAR", "Ananya Rao", "9899776655"),
                ("TN-07-EV-3302", "EV", "Vikram Iyer", "9840556677"),
                ("GJ-01-KL-2190", "CAR", "Meera Patel", "9825334411"),
            ]
            conn.executemany(
                "INSERT INTO vehicles (plate_number, vehicle_type, owner_name, phone) VALUES (?, ?, ?, ?)",
                vehicles,
            )

            tickets = [
                ("TKT-1001", "DL-01-AB-4321", "CAR", "A-101", (now - timedelta(hours=2, minutes=18)).isoformat(), None, 0.0, "ACTIVE"),
                ("TKT-1002", "KA-05-MN-7789", "CAR", "A-103", (now - timedelta(minutes=52)).isoformat(), None, 0.0, "ACTIVE"),
                ("TKT-1003", "MH-12-EV-9001", "EV", "B-101", (now - timedelta(hours=3, minutes=5)).isoformat(), None, 0.0, "ACTIVE"),
                ("TKT-1004", "UP-16-XY-5540", "SUV", "B-104", (now - timedelta(hours=1, minutes=40)).isoformat(), None, 0.0, "ACTIVE"),
                ("TKT-1005", "HR-26-MC-1024", "MOTORCYCLE", "C-201", (now - timedelta(minutes=35)).isoformat(), None, 0.0, "ACTIVE"),
                # Completed historical tickets for revenue analytics
                ("TKT-0998", "GJ-01-KL-2190", "CAR", "A-102", (now - timedelta(hours=6)).isoformat(), (now - timedelta(hours=3, minutes=15)).isoformat(), 120.00, "PAID"),
                ("TKT-0999", "TN-07-EV-3302", "EV", "B-102", (now - timedelta(hours=5)).isoformat(), (now - timedelta(hours=2, minutes=45)).isoformat(), 180.00, "PAID"),
            ]
            conn.executemany(
                """
                INSERT INTO parking_tickets
                (ticket_id, plate_number, vehicle_type, slot_id, entry_time, exit_time, amount_due, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                tickets,
            )

            reservations = [
                ("RES-501", "DL-09-RS-8812", "CAR", "A-104", "Ananya Rao", (now + timedelta(minutes=25)).isoformat(), (now + timedelta(hours=3, minutes=25)).isoformat(), "CONFIRMED"),
                ("RES-502", "TN-07-EV-3302", "EV", "B-103", "Vikram Iyer", (now + timedelta(minutes=45)).isoformat(), (now + timedelta(hours=2, minutes=45)).isoformat(), "CONFIRMED"),
            ]
            conn.executemany(
                """
                INSERT INTO reservations
                (reservation_id, plate_number, vehicle_type, slot_id, owner_name, start_time, end_time, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                reservations,
            )

            payments = [
                ("PAY-9001", "TKT-0998", 120.00, "UPI", (now - timedelta(hours=3, minutes=15)).isoformat()),
                ("PAY-9002", "TKT-0999", 180.00, "CARD", (now - timedelta(hours=2, minutes=45)).isoformat()),
            ]
            conn.executemany(
                "INSERT INTO payments (payment_id, ticket_id, amount, method, paid_at) VALUES (?, ?, ?, ?, ?)",
                payments,
            )
