"""HTTP server exposing the Smart Parking REST API and web dashboard."""

from __future__ import annotations

import json
import mimetypes
from dataclasses import asdict
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict
from urllib.parse import urlparse

from src.database import ParkingDatabase
from src.service import ParkingError, SmartParkingService

ROOT_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT_DIR / "web"


def make_handler(service: SmartParkingService):
    class SmartParkingHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            return  # Keep console output clean during tests and screenshot runs

        def _send_json(self, status: int, payload: Dict[str, Any]) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _read_json(self) -> Dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            return json.loads(raw.decode("utf-8"))

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/api/dashboard":
                self._send_json(HTTPStatus.OK, service.get_dashboard_state())
                return

            rel = "index.html" if parsed.path == "/" else parsed.path.lstrip("/")
            target = (WEB_DIR / rel).resolve()
            if not str(target).startswith(str(WEB_DIR.resolve())) or not target.is_file():
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})
                return

            mime, _ = mimetypes.guess_type(str(target))
            data = target.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", f"{mime or 'application/octet-stream'}; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            try:
                body = self._read_json()
                if parsed.path == "/api/checkin":
                    ticket = service.check_in(
                        plate_number=body["plate_number"],
                        vehicle_type=body["vehicle_type"],
                        owner_name=body["owner_name"],
                        phone=body.get("phone", ""),
                    )
                    self._send_json(HTTPStatus.CREATED, {"ticket": asdict(ticket)})
                elif parsed.path == "/api/checkout":
                    receipt = service.check_out(
                        ticket_id=body["ticket_id"],
                        payment_method=body.get("payment_method", "CARD"),
                    )
                    self._send_json(HTTPStatus.OK, {"receipt": receipt})
                elif parsed.path == "/api/reservations":
                    reservation = service.create_reservation(
                        plate_number=body["plate_number"],
                        vehicle_type=body["vehicle_type"],
                        owner_name=body["owner_name"],
                        duration_hours=int(body.get("duration_hours", 3)),
                    )
                    self._send_json(HTTPStatus.CREATED, {"reservation": asdict(reservation)})
                elif parsed.path == "/api/reservations/cancel":
                    service.cancel_reservation(body["reservation_id"])
                    self._send_json(HTTPStatus.OK, {"status": "cancelled"})
                elif parsed.path == "/api/slots/maintenance":
                    service.set_slot_maintenance(
                        slot_id=body["slot_id"],
                        maintenance=bool(body["maintenance"]),
                    )
                    self._send_json(HTTPStatus.OK, {"status": "updated"})
                else:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Unknown API endpoint"})
            except (ParkingError, KeyError, ValueError) as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})

    return SmartParkingHandler


def run_server(host: str = "127.0.0.1", port: int = 8080, db_path: str | Path = "smart_parking.db") -> None:
    db = ParkingDatabase(db_path)
    db.seed_demo_data()
    service = SmartParkingService(db)
    server = ThreadingHTTPServer((host, port), make_handler(service))
    print(f"Smart Parking Management System running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
