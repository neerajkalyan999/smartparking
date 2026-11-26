"""Domain models and enumerations for the Smart Parking Management System."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class VehicleType(str, Enum):
    MOTORCYCLE = "MOTORCYCLE"
    CAR = "CAR"
    SUV = "SUV"
    EV = "EV"


class SlotStatus(str, Enum):
    AVAILABLE = "AVAILABLE"
    OCCUPIED = "OCCUPIED"
    RESERVED = "RESERVED"
    MAINTENANCE = "MAINTENANCE"


class TicketStatus(str, Enum):
    ACTIVE = "ACTIVE"
    PAID = "PAID"
    CANCELLED = "CANCELLED"


class ReservationStatus(str, Enum):
    CONFIRMED = "CONFIRMED"
    CHECKED_IN = "CHECKED_IN"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"


@dataclass
class TariffPolicy:
    vehicle_type: VehicleType
    hourly_rate: float
    grace_minutes: int = 15
    daily_cap: float = 400.0


@dataclass
class ParkingSlot:
    slot_id: str
    zone: str
    floor: int
    supported_type: VehicleType
    status: SlotStatus = SlotStatus.AVAILABLE
    has_ev_charger: bool = False


@dataclass
class Vehicle:
    plate_number: str
    vehicle_type: VehicleType
    owner_name: str
    phone: str = ""


@dataclass
class ParkingTicket:
    ticket_id: str
    plate_number: str
    vehicle_type: VehicleType
    slot_id: str
    entry_time: str
    exit_time: Optional[str] = None
    amount_due: float = 0.0
    status: TicketStatus = TicketStatus.ACTIVE


@dataclass
class Reservation:
    reservation_id: str
    plate_number: str
    vehicle_type: VehicleType
    slot_id: str
    owner_name: str
    start_time: str
    end_time: str
    status: ReservationStatus = ReservationStatus.CONFIRMED


@dataclass
class Payment:
    payment_id: str
    ticket_id: str
    amount: float
    method: str
    paid_at: str
