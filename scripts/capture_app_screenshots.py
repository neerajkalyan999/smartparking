"""Run the live Smart Parking server, perform real transactions, and capture UI screenshots."""

from __future__ import annotations

import json
import subprocess
import tempfile
import threading
import time
import urllib.parse
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from src.database import ParkingDatabase
from src.server import make_handler
from src.service import SmartParkingService

ROOT = Path(__file__).resolve().parent.parent
ARTIFACTS = ROOT / "artifacts"
ARTIFACTS.mkdir(exist_ok=True)

BROWSER_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]


def find_browser() -> str:
    for path in BROWSER_CANDIDATES:
        if Path(path).exists():
            return path
    raise FileNotFoundError("No headless browser found.")


def post_json(url: str, payload: dict) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        return json.loads(resp.read().decode("utf-8"))


def snap(browser: str, url: str, out_path: Path, width: int = 1420, height: int = 1040) -> None:
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        f"--window-size={width},{height}",
        "--force-device-scale-factor=2",
        "--virtual-time-budget=2500",
        f"--screenshot={out_path}",
        url,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Captured {out_path}")


def main() -> None:
    browser = find_browser()
    with tempfile.TemporaryDirectory() as tmp:
        db_path = Path(tmp) / "screenshot_demo.db"
        db = ParkingDatabase(db_path)
        db.seed_demo_data()
        service = SmartParkingService(db)

        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(service))
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{port}"
        time.sleep(0.4)
        try:
            # 1. Initial live dashboard
            snap(browser, f"{base}/", ARTIFACTS / "app_dashboard.png")

            # 2. Perform real Check-In via API and capture updated dashboard + notification
            ci = post_json(
                f"{base}/api/checkin",
                {
                    "plate_number": "DL-04-CA-9988",
                    "vehicle_type": "CAR",
                    "owner_name": "Siddharth Nair",
                    "phone": "9810011223",
                },
            )
            t_id = ci["ticket"]["ticket_id"]
            slot_id = ci["ticket"]["slot_id"]
            msg1 = urllib.parse.quote(f"Ticket {t_id} issued — Assigned to slot {slot_id}")
            snap(browser, f"{base}/?toast={msg1}", ARTIFACTS / "app_checkin.png")

            # 3. Perform real Check-Out + switch to Reserve Slot tab
            co = post_json(
                f"{base}/api/checkout",
                {"ticket_id": "TKT-1001", "payment_method": "UPI"},
            )
            r = co["receipt"]
            msg2 = urllib.parse.quote(
                f"Checked out {r['plate_number']} ({r['slot_id']}) — Paid ${r['amount_paid']:.2f} [{r['payment_id']}]"
            )
            snap(browser, f"{base}/?tab=reserve&toast={msg2}", ARTIFACTS / "app_checkout_reserve.png")
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    main()
