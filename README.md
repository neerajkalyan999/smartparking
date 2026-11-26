# ParkIQ — Smart Parking Management System

Automated Smart Parking Management System built with Python 3, SQLite3, and a responsive HTML/CSS/JavaScript dashboard.

## Features
- **Live Slot Map** across 3 zones / 2 floors (`AVAILABLE`, `OCCUPIED`, `RESERVED`, `MAINTENANCE`)
- **Automated Vehicle Check-In** with vehicle-type matching (`MOTORCYCLE`, `CAR`, `SUV`, `EV`) and reservation claiming
- **Advance Reservations** (`1–24 hours`) and instant cancellation
- **Automated Tariff & Billing Engine** (15-minute grace period, ceiling-hour rounding, daily caps)
- **REST JSON API** + **12 Automated Unit & Integration Tests**

## Run Locally
```bash
python -m src.server
```
Open `http://127.0.0.1:8080` in your browser.

## Run Tests
```bash
python -m unittest tests/test_parking.py -v
```
