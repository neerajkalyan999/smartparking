"""Generate crisp UML 2.5 diagrams as SVG-backed HTML and render to high-DPI PNGs."""

from __future__ import annotations

import subprocess
from pathlib import Path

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
    raise FileNotFoundError("Neither msedge.exe nor chrome.exe was found.")


COMMON_HEAD = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8"/>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background: #ffffff; font-family: "Segoe UI", Arial, sans-serif; display: flex; justify-content: center; align-items: flex-start; padding: 12px; }
  svg { display: block; background: #ffffff; }
  .title { font-size: 20px; font-weight: 700; fill: #0f172a; }
  .subtitle { font-size: 12.5px; fill: #475569; }
  .label { font-size: 12.5px; fill: #0f172a; font-weight: 600; }
  .small { font-size: 11px; fill: #334155; }
  .mono { font-family: Consolas, "Courier New", monospace; font-size: 11px; fill: #1e293b; }
  .stereo { font-size: 10.5px; fill: #475569; font-style: italic; }
</style>
</head>
<body>
"""

COMMON_TAIL = """
</body>
</html>
"""

DEFS = """
<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M 0 1 L 10 5 L 0 9 z" fill="#1e293b"/>
  </marker>
  <marker id="open-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
    <path d="M 1 1 L 9 5 L 1 9" fill="none" stroke="#1e293b" stroke-width="1.6"/>
  </marker>
  <marker id="diamond-filled" viewBox="0 0 14 10" refX="13" refY="5" markerWidth="10" markerHeight="8" orient="auto-start-reverse">
    <path d="M 0 5 L 7 1 L 14 5 L 7 9 z" fill="#1e293b"/>
  </marker>
</defs>
"""


def actor_svg(x: int, y: int, name: str) -> str:
    return f"""
    <g transform="translate({x},{y})">
      <circle cx="0" cy="-28" r="11" fill="#eff6ff" stroke="#1d4ed8" stroke-width="2"/>
      <line x1="0" y1="-17" x2="0" y2="10" stroke="#1d4ed8" stroke-width="2"/>
      <line x1="-16" y1="-8" x2="16" y2="-8" stroke="#1d4ed8" stroke-width="2"/>
      <line x1="0" y1="10" x2="-12" y2="30" stroke="#1d4ed8" stroke-width="2"/>
      <line x1="0" y1="10" x2="12" y2="30" stroke="#1d4ed8" stroke-width="2"/>
      <text x="0" y="47" text-anchor="middle" class="label">{name}</text>
    </g>
    """


def use_case_svg(cx: int, cy: int, rx: int, ry: int, lines: list[str]) -> str:
    tspans = ""
    start_y = cy - (len(lines) - 1) * 7
    for idx, line in enumerate(lines):
        tspans += f'<text x="{cx}" y="{start_y + idx * 15}" text-anchor="middle" dominant-baseline="middle" class="label">{line}</text>'
    return f"""
    <ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#f8fafc" stroke="#2563eb" stroke-width="1.8"/>
    {tspans}
    """


def build_use_case() -> tuple[str, int, int]:
    w, h = 1120, 660
    svg = f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">
    {DEFS}
    <text x="{w//2}" y="30" text-anchor="middle" class="title">Use Case Diagram — Smart Parking Management System</text>
    <text x="{w//2}" y="50" text-anchor="middle" class="subtitle">Actors, System Boundary, and Core Functional Use Cases</text>

    <!-- System Boundary -->
    <rect x="230" y="72" width="660" height="560" rx="14" fill="#ffffff" stroke="#0f172a" stroke-width="2.2"/>
    <text x="560" y="96" text-anchor="middle" class="label" style="font-size:14px;">Smart Parking Management System (ParkIQ)</text>

    <!-- Actors -->
    {actor_svg(105, 190, "Driver")}
    {actor_svg(105, 470, "Gate / ANPR Sensor")}
    {actor_svg(1015, 250, "Parking Attendant")}
    {actor_svg(1015, 435, "Payment Gateway")}
    {actor_svg(1015, 565, "System Admin")}

    <!-- Use Cases -->
    {use_case_svg(430, 155, 125, 30, ["View Live Slot Availability"])}
    {use_case_svg(430, 240, 125, 30, ["Reserve Parking Slot"])}
    {use_case_svg(705, 195, 120, 28, ["Cancel Reservation"])}
    {use_case_svg(430, 340, 130, 32, ["Vehicle Check-In &amp;", "Slot Allocation"])}
    {use_case_svg(705, 325, 125, 30, ["Verify Slot Availability"])}
    {use_case_svg(430, 445, 130, 32, ["Vehicle Check-Out &amp;", "Fee Calculation"])}
    {use_case_svg(705, 445, 125, 30, ["Process Digital Payment"])}
    {use_case_svg(560, 560, 165, 32, ["Manage Tariffs, Maintenance", "&amp; Revenue Reports"])}

    <!-- Actor Associations -->
    <line x1="125" y1="185" x2="305" y2="155" stroke="#334155" stroke-width="1.5"/>
    <line x1="125" y1="195" x2="305" y2="240" stroke="#334155" stroke-width="1.5"/>
    <line x1="125" y1="205" x2="300" y2="338" stroke="#334155" stroke-width="1.5"/>
    <line x1="125" y1="215" x2="300" y2="442" stroke="#334155" stroke-width="1.5"/>
    <line x1="125" y1="465" x2="302" y2="352" stroke="#334155" stroke-width="1.5"/>

    <line x1="990" y1="235" x2="825" y2="195" stroke="#334155" stroke-width="1.5"/>
    <path d="M 990 250 L 860 250 L 555 335" fill="none" stroke="#334155" stroke-width="1.5"/>
    <path d="M 990 265 L 875 375 L 555 435" fill="none" stroke="#334155" stroke-width="1.5"/>
    <line x1="990" y1="435" x2="830" y2="445" stroke="#334155" stroke-width="1.5"/>
    <line x1="990" y1="560" x2="725" y2="560" stroke="#334155" stroke-width="1.5"/>

    <!-- Include / Extend -->
    <line x1="585" y1="205" x2="545" y2="230" stroke="#475569" stroke-width="1.4" stroke-dasharray="5,4" marker-end="url(#open-arrow)"/>
    <text x="580" y="240" class="stereo">&lt;&lt;extend&gt;&gt;</text>

    <line x1="558" y1="335" x2="582" y2="322" stroke="#475569" stroke-width="1.4" stroke-dasharray="5,4" marker-end="url(#open-arrow)"/>
    <text x="570" y="290" text-anchor="middle" class="stereo">&lt;&lt;include&gt;&gt;</text>

    <line x1="560" y1="445" x2="580" y2="440" stroke="#475569" stroke-width="1.4" stroke-dasharray="5,4" marker-end="url(#open-arrow)"/>
    <text x="570" y="422" text-anchor="middle" class="stereo">&lt;&lt;include&gt;&gt;</text>
    </svg>"""
    return COMMON_HEAD + svg + COMMON_TAIL, w + 24, h + 24


def build_sequence() -> tuple[str, int, int]:
    w, h = 1140, 720
    lifelines = [
        (110, "driver : Driver"),
        (330, "ui : WebDashboard"),
        (580, "svc : SmartParkingService"),
        (820, "db : ParkingDatabase"),
        (1035, "pg : PaymentGateway"),
    ]
    ll_svg = ""
    for lx, title in lifelines:
        ll_svg += f"""
        <rect x="{lx - 85}" y="70" width="170" height="36" rx="6" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.8"/>
        <text x="{lx}" y="93" text-anchor="middle" class="label">{title}</text>
        <line x1="{lx}" y1="106" x2="{lx}" y2="685" stroke="#64748b" stroke-width="1.5" stroke-dasharray="6,5"/>
        """

    def msg(x1: int, x2: int, y: int, label: str, dashed: bool = False) -> str:
        dash = 'stroke-dasharray="5,4"' if dashed else ""
        mid = (x1 + x2) // 2
        return f"""
        <line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="#0f172a" stroke-width="1.6" {dash} marker-end="url(#arrow)"/>
        <rect x="{mid - 105}" y="{y - 19}" width="210" height="16" fill="#ffffff"/>
        <text x="{mid}" y="{y - 7}" text-anchor="middle" class="small">{label}</text>
        """

    svg = f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">
    {DEFS}
    <text x="{w//2}" y="28" text-anchor="middle" class="title">Sequence Diagram — Vehicle Check-In, Slot Allocation &amp; Check-Out</text>
    <text x="{w//2}" y="48" text-anchor="middle" class="subtitle">End-to-End Interaction Across Presentation, Service, Persistence, and Payment Layers</text>
    {ll_svg}

    <!-- Activation bars -->
    <rect x="324" y="135" width="12" height="215" fill="#dbeafe" stroke="#2563eb"/>
    <rect x="574" y="155" width="12" height="180" fill="#dbeafe" stroke="#2563eb"/>
    <rect x="814" y="175" width="12" height="145" fill="#dbeafe" stroke="#2563eb"/>

    <!-- Phase 1: Check-In -->
    {msg(110, 324, 140, "1: submitCheckIn(plate, type, owner)")}
    {msg(336, 574, 165, "2: POST /api/checkin -> check_in()")}
    {msg(586, 814, 190, "3: queryConfirmedReservation(plate)")}

    <!-- Alt box -->
    <rect x="470" y="210" width="420" height="92" rx="4" fill="none" stroke="#475569" stroke-width="1.4"/>
    <rect x="470" y="210" width="52" height="20" fill="#e2e8f0" stroke="#475569"/>
    <text x="496" y="224" text-anchor="middle" class="small" style="font-weight:700;">alt</text>
    <text x="530" y="224" class="small">[Confirmed reservation exists]</text>
    {msg(586, 814, 245, "4a: markReservationCheckedIn(res_id)")}
    <line x1="470" y1="258" x2="890" y2="258" stroke="#475569" stroke-dasharray="4,4"/>
    <text x="530" y="273" class="small">[Walk-in arrival]</text>
    {msg(586, 814, 292, "4b: findFirstAvailableSlot(vehicle_type)")}

    {msg(586, 814, 320, "5: updateSlot(OCCUPIED) &amp; insertTicket()")}
    {msg(574, 336, 338, "6: 201 Created (ParkingTicket)", dashed=True)}
    {msg(324, 110, 355, "7: displayTicket &amp; Assigned Slot", dashed=True)}

    <!-- Separator -->
    <line x1="50" y1="382" x2="1090" y2="382" stroke="#cbd5e1" stroke-width="1.5" stroke-dasharray="8,4"/>
    <rect x="455" y="370" width="230" height="22" rx="11" fill="#f1f5f9" stroke="#94a3b8"/>
    <text x="570" y="385" text-anchor="middle" class="small" style="font-weight:700;">Later: Vehicle Exit &amp; Settlement</text>

    <!-- Activation bars phase 2 -->
    <rect x="324" y="415" width="12" height="245" fill="#dbeafe" stroke="#2563eb"/>
    <rect x="574" y="435" width="12" height="210" fill="#dbeafe" stroke="#2563eb"/>
    <rect x="814" y="455" width="12" height="175" fill="#dbeafe" stroke="#2563eb"/>
    <rect x="1029" y="515" width="12" height="55" fill="#dcfce7" stroke="#16a34a"/>

    {msg(110, 324, 420, "8: clickCheckOut(ticket_id)")}
    {msg(336, 574, 445, "9: POST /api/checkout -> check_out()")}
    {msg(586, 814, 470, "10: fetchTicket &amp; TariffPolicy")}
    {msg(574, 574, 495, "11: calculate_fee(grace=15m, cap)")}
    {msg(586, 1029, 525, "12: authorizePayment(amount, method)")}
    {msg(1029, 586, 560, "13: paymentApproved(payment_id)", dashed=True)}
    {msg(586, 814, 592, "14: markTicketPaid &amp; insertPayment()")}
    {msg(586, 814, 618, "15: releaseSlot(AVAILABLE)")}
    {msg(574, 336, 640, "16: 200 OK (Receipt JSON)", dashed=True)}
    {msg(324, 110, 660, "17: showDigitalReceipt &amp; Open Gate", dashed=True)}
    </svg>"""
    return COMMON_HEAD + svg + COMMON_TAIL, w + 24, h + 24


def build_state_machine() -> tuple[str, int, int]:
    w, h = 1120, 650

    def state_box(x: int, y: int, bw: int, bh: int, name: str, sub: str, color: str = "#eff6ff", stroke: str = "#2563eb") -> str:
        return f"""
        <rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="12" fill="{color}" stroke="{stroke}" stroke-width="2"/>
        <text x="{x + bw//2}" y="{y + 22}" text-anchor="middle" class="label">{name}</text>
        <line x1="{x}" y1="{y + 32}" x2="{x + bw}" y2="{y + 32}" stroke="{stroke}" stroke-width="1"/>
        <text x="{x + bw//2}" y="{y + 50}" text-anchor="middle" class="small">{sub}</text>
        """

    svg = f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">
    {DEFS}
    <text x="{w//2}" y="28" text-anchor="middle" class="title">State Machine Diagram — ParkingSlot &amp; ParkingTicket Lifecycles</text>
    <text x="{w//2}" y="48" text-anchor="middle" class="subtitle">Valid States, Guard Conditions, and Trigger Events Enforced by SmartParkingService</text>

    <!-- Panel A: ParkingSlot -->
    <rect x="25" y="70" width="1070" height="330" rx="12" fill="#fafafa" stroke="#cbd5e1" stroke-width="1.6"/>
    <text x="45" y="96" class="label" style="font-size:14px;">(A) ParkingSlot State Machine</text>

    <!-- Initial -->
    <circle cx="85" cy="215" r="11" fill="#0f172a"/>
    <line x1="96" y1="215" x2="165" y2="215" stroke="#0f172a" stroke-width="1.8" marker-end="url(#arrow)"/>

    {state_box(165, 180, 175, 70, "AVAILABLE", "entry / ready for assignment", "#f0fdf4", "#16a34a")}
    {state_box(495, 105, 185, 70, "RESERVED", "entry / held for reservation", "#fffbeb", "#d97706")}
    {state_box(840, 180, 185, 70, "OCCUPIED", "do / active ticket running", "#fef2f2", "#dc2626")}
    {state_box(165, 310, 175, 68, "MAINTENANCE", "entry / excluded from pool", "#f1f5f9", "#475569")}

    <!-- AVAILABLE -> RESERVED -->
    <path d="M 300 180 Q 380 125 495 135" fill="none" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <text x="372" y="132" text-anchor="middle" class="small">create_reservation()</text>

    <!-- RESERVED -> AVAILABLE -->
    <path d="M 495 155 Q 405 170 340 195" fill="none" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <text x="425" y="187" text-anchor="middle" class="small">cancel_reservation()</text>

    <!-- RESERVED -> OCCUPIED -->
    <path d="M 680 140 Q 775 145 840 195" fill="none" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <text x="775" y="138" text-anchor="middle" class="small">check_in() [has reservation]</text>

    <!-- AVAILABLE -> OCCUPIED -->
    <path d="M 340 212 L 840 212" fill="none" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <text x="590" y="204" text-anchor="middle" class="small">check_in() [walk-in]</text>

    <!-- OCCUPIED -> AVAILABLE -->
    <path d="M 840 232 Q 590 278 340 232" fill="none" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <text x="590" y="272" text-anchor="middle" class="small">check_out() / release slot</text>

    <!-- AVAILABLE <-> MAINTENANCE -->
    <line x1="215" y1="250" x2="215" y2="310" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <text x="148" y="285" text-anchor="middle" class="small">set_maintenance(true)</text>
    <line x1="290" y1="310" x2="290" y2="250" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <text x="372" y="285" text-anchor="middle" class="small">set_maintenance(false)</text>

    <!-- Panel B: ParkingTicket -->
    <rect x="25" y="420" width="1070" height="205" rx="12" fill="#fafafa" stroke="#cbd5e1" stroke-width="1.6"/>
    <text x="45" y="446" class="label" style="font-size:14px;">(B) ParkingTicket State Machine</text>

    <circle cx="85" cy="530" r="11" fill="#0f172a"/>
    <line x1="96" y1="530" x2="180" y2="530" stroke="#0f172a" stroke-width="1.8" marker-end="url(#arrow)"/>
    <text x="138" y="518" text-anchor="middle" class="small">check_in()</text>

    {state_box(180, 495, 195, 70, "ACTIVE", "do / accruing elapsed time", "#eff6ff", "#2563eb")}
    {state_box(550, 465, 200, 68, "PAID", "entry / record payment &amp; exit", "#f0fdf4", "#16a34a")}
    {state_box(550, 548, 200, 64, "CANCELLED", "entry / voided by admin", "#f1f5f9", "#475569")}

    <line x1="375" y1="518" x2="550" y2="498" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <text x="462" y="493" text-anchor="middle" class="small">check_out() [paid]</text>

    <line x1="375" y1="544" x2="550" y2="578" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <text x="462" y="578" text-anchor="middle" class="small">void_ticket() [admin]</text>

    <!-- Final state -->
    <circle cx="885" cy="530" r="14" fill="none" stroke="#0f172a" stroke-width="2"/>
    <circle cx="885" cy="530" r="8" fill="#0f172a"/>
    <line x1="750" y1="498" x2="871" y2="525" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <line x1="750" y1="578" x2="871" y2="536" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    </svg>"""
    return COMMON_HEAD + svg + COMMON_TAIL, w + 24, h + 24


def build_activity() -> tuple[str, int, int]:
    w, h = 1040, 825

    def act(cx: int, cy: int, bw: int, bh: int, label: str, fill: str = "#eff6ff") -> str:
        return f"""
        <rect x="{cx - bw//2}" y="{cy - bh//2}" width="{bw}" height="{bh}" rx="18" fill="{fill}" stroke="#1d4ed8" stroke-width="1.8"/>
        <text x="{cx}" y="{cy + 4}" text-anchor="middle" class="label">{label}</text>
        """

    def dec(cx: int, cy: int, label: str) -> str:
        return f"""
        <polygon points="{cx},{cy-28} {cx+95},{cy} {cx},{cy+28} {cx-95},{cy}" fill="#fffbeb" stroke="#d97706" stroke-width="1.8"/>
        <text x="{cx}" y="{cy + 4}" text-anchor="middle" class="small" style="font-weight:700;">{label}</text>
        """

    svg = f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">
    {DEFS}
    <text x="{w//2}" y="28" text-anchor="middle" class="title">Activity Diagram — Automated Parking Entry, Allocation &amp; Exit</text>
    <text x="{w//2}" y="48" text-anchor="middle" class="subtitle">Control Flow Including Decision Branches and Parallel Slot/Ticket Updates</text>

    <!-- Initial -->
    <circle cx="420" cy="78" r="11" fill="#0f172a"/>
    <line x1="420" y1="89" x2="420" y2="112" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>

    {act(420, 132, 260, 40, "Vehicle Arrives &amp; Scans License Plate")}
    <line x1="420" y1="152" x2="420" y2="178" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>

    {dec(420, 206, "Confirmed Reservation?")}

    <!-- Yes branch -->
    <path d="M 325 206 L 185 206 L 185 268" fill="none" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <text x="250" y="198" text-anchor="middle" class="small">[Yes]</text>
    {act(185, 290, 220, 42, "Claim Pre-Assigned Slot")}

    <!-- No branch -->
    <path d="M 515 206 L 675 206 L 675 235" fill="none" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <text x="595" y="198" text-anchor="middle" class="small">[No]</text>
    {dec(675, 263, "Matching Slot Free?")}

    <!-- Lot Full -->
    <path d="M 770 263 L 895 263 L 895 292" fill="none" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <text x="832" y="255" text-anchor="middle" class="small">[No]</text>
    {act(895, 314, 190, 42, "Raise Lot Full Alert", "#fef2f2")}
    <line x1="895" y1="335" x2="895" y2="365" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <circle cx="895" cy="378" r="12" fill="none" stroke="#dc2626" stroke-width="2"/>
    <line x1="887" y1="370" x2="903" y2="386" stroke="#dc2626" stroke-width="2"/>
    <line x1="903" y1="370" x2="887" y2="386" stroke="#dc2626" stroke-width="2"/>

    <!-- Free slot Yes -->
    <line x1="675" y1="291" x2="675" y2="320" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <text x="698" y="310" class="small">[Yes]</text>
    {act(675, 342, 235, 42, "Allocate Lowest Floor/Zone Slot")}

    <!-- Merge to Fork -->
    <path d="M 185 311 L 185 395 L 410 395 L 410 416" fill="none" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <path d="M 675 363 L 675 395 L 430 395 L 430 416" fill="none" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>

    <!-- Fork bar -->
    <rect x="270" y="416" width="300" height="7" rx="3" fill="#0f172a"/>
    <line x1="330" y1="423" x2="290" y2="452" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <line x1="510" y1="423" x2="550" y2="452" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>

    {act(290, 474, 210, 40, "Set Slot Status = OCCUPIED")}
    {act(550, 474, 220, 40, "Create ACTIVE ParkingTicket")}

    <!-- Join bar -->
    <line x1="290" y1="494" x2="330" y2="520" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <line x1="550" y1="494" x2="510" y2="520" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <rect x="270" y="520" width="300" height="7" rx="3" fill="#0f172a"/>

    <line x1="420" y1="527" x2="420" y2="548" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    {act(420, 568, 290, 40, "Driver Parks &amp; Later Requests Exit")}
    <line x1="420" y1="588" x2="420" y2="610" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    {act(420, 630, 320, 40, "Calculate Fee (15m Grace + Daily Cap)")}
    <line x1="420" y1="650" x2="420" y2="670" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>

    {dec(420, 698, "Fee > $0.00?")}
    <path d="M 515 698 L 690 698 L 690 718" fill="none" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <text x="595" y="690" text-anchor="middle" class="small">[Yes]</text>
    {act(690, 738, 220, 38, "Process UPI / Card Payment", "#f0fdf4")}

    <path d="M 325 698 L 195 698 L 195 752 L 285 752" fill="none" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <text x="255" y="690" text-anchor="middle" class="small">[No — Grace]</text>

    <path d="M 580 738 L 560 738 L 560 752 L 550 752" fill="none" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    {act(420, 752, 260, 38, "Mark Ticket PAID &amp; Slot AVAILABLE")}

    <!-- Final -->
    <line x1="420" y1="771" x2="420" y2="788" stroke="#0f172a" stroke-width="1.7" marker-end="url(#arrow)"/>
    <circle cx="420" cy="803" r="13" fill="none" stroke="#0f172a" stroke-width="2"/>
    <circle cx="420" cy="803" r="7" fill="#0f172a"/>
    </svg>"""
    return COMMON_HEAD + svg + COMMON_TAIL, w + 24, h + 24


def build_class() -> tuple[str, int, int]:
    w, h = 1180, 740

    def cls_box(x: int, y: int, bw: int, name: str, attrs: list[str], methods: list[str], stereo: str = "") -> str:
        head_h = 44 if stereo else 30
        attr_h = max(24, len(attrs) * 16 + 10)
        meth_h = max(24, len(methods) * 16 + 10)
        total_h = head_h + attr_h + meth_h
        out = f'<rect x="{x}" y="{y}" width="{bw}" height="{total_h}" rx="6" fill="#ffffff" stroke="#1e293b" stroke-width="1.8"/>'
        out += f'<rect x="{x}" y="{y}" width="{bw}" height="{head_h}" rx="6" fill="#eff6ff" stroke="#1e293b" stroke-width="1.6"/>'
        if stereo:
            out += f'<text x="{x + bw//2}" y="{y + 15}" text-anchor="middle" class="stereo">{stereo}</text>'
            out += f'<text x="{x + bw//2}" y="{y + 34}" text-anchor="middle" class="label">{name}</text>'
        else:
            out += f'<text x="{x + bw//2}" y="{y + 20}" text-anchor="middle" class="label">{name}</text>'
        y1 = y + head_h
        for idx, a in enumerate(attrs):
            out += f'<text x="{x + 10}" y="{y1 + 16 + idx * 16}" class="mono">{a}</text>'
        y2 = y1 + attr_h
        out += f'<line x1="{x}" y1="{y2}" x2="{x + bw}" y2="{y2}" stroke="#1e293b" stroke-width="1.2"/>'
        for idx, m in enumerate(methods):
            out += f'<text x="{x + 10}" y="{y2 + 16 + idx * 16}" class="mono">{m}</text>'
        return out

    svg = f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">
    {DEFS}
    <text x="{w//2}" y="28" text-anchor="middle" class="title">Class Diagram — Smart Parking Management System Domain Model</text>
    <text x="{w//2}" y="48" text-anchor="middle" class="subtitle">Implemented Classes, Attributes, Operations, Enumerations, and Relationships (src/models.py &amp; src/service.py)</text>

    <!-- Service & DB -->
    {cls_box(390, 70, 390, "SmartParkingService",
             ["- db: ParkingDatabase"],
             ["+ get_tariff(type: VehicleType): TariffPolicy",
              "+ calculate_fee(type, entry, exit): float",
              "+ check_in(plate, type, owner, phone): ParkingTicket",
              "+ check_out(ticket_id, method): dict",
              "+ create_reservation(plate, type, owner, hrs): Reservation",
              "+ cancel_reservation(reservation_id): void",
              "+ set_slot_maintenance(slot_id, flag): void",
              "+ get_dashboard_state(): dict"])}

    {cls_box(870, 85, 275, "ParkingDatabase",
             ["- db_path: str"],
             ["+ connect(): Connection",
              "+ initialize(): void",
              "+ seed_demo_data(): void"])}

    {cls_box(40, 85, 265, "TariffPolicy",
             ["+ vehicle_type: VehicleType",
              "+ hourly_rate: float",
              "+ grace_minutes: int",
              "+ daily_cap: float"],
             ["+ applies_to(type): bool"])}

    <!-- Core Entities -->
    {cls_box(40, 330, 265, "ParkingSlot",
             ["+ slot_id: str",
              "+ zone: str",
              "+ floor: int",
              "+ supported_type: VehicleType",
              "+ status: SlotStatus",
              "+ has_ev_charger: bool"],
             ["+ is_available(): bool"])}

    {cls_box(360, 330, 275, "ParkingTicket",
             ["+ ticket_id: str",
              "+ plate_number: str",
              "+ vehicle_type: VehicleType",
              "+ slot_id: str",
              "+ entry_time: str",
              "+ exit_time: Optional[str]",
              "+ amount_due: float",
              "+ status: TicketStatus"],
             ["+ is_active(): bool"])}

    {cls_box(685, 330, 240, "Reservation",
             ["+ reservation_id: str",
              "+ plate_number: str",
              "+ vehicle_type: VehicleType",
              "+ slot_id: str",
              "+ owner_name: str",
              "+ start_time: str",
              "+ end_time: str",
              "+ status: ReservationStatus"],
             ["+ can_cancel(): bool"])}

    {cls_box(965, 330, 185, "Payment",
             ["+ payment_id: str",
              "+ ticket_id: str",
              "+ amount: float",
              "+ method: str",
              "+ paid_at: str"],
             ["+ receipt_summary(): str"])}

    {cls_box(360, 580, 275, "Vehicle",
             ["+ plate_number: str",
              "+ vehicle_type: VehicleType",
              "+ owner_name: str",
              "+ phone: str"],
             ["+ normalized_plate(): str"])}

    <!-- Enums -->
    {cls_box(40, 560, 265, "VehicleType &amp; SlotStatus",
             ["MOTORCYCLE | CAR | SUV | EV",
              "AVAILABLE | OCCUPIED",
              "RESERVED | MAINTENANCE"],
             ["Typed Python Enum classes"],
             stereo="&lt;&lt;enumeration&gt;&gt;")}

    {cls_box(700, 595, 320, "ReservationStatus &amp; TicketStatus",
             ["CONFIRMED | CHECKED_IN | CANCELLED",
              "EXPIRED | ACTIVE | PAID"],
             ["Enum constraints persisted in SQLite"],
             stereo="&lt;&lt;enumeration&gt;&gt;")}

    <!-- Connectors -->
    <!-- Service -> DB (aggregation/uses) -->
    <line x1="780" y1="145" x2="870" y2="145" stroke="#1e293b" stroke-width="1.6" marker-start="url(#diamond-filled)" marker-end="url(#open-arrow)"/>
    <text x="825" y="137" text-anchor="middle" class="small">1</text>

    <!-- Service -> TariffPolicy -->
    <line x1="390" y1="145" x2="305" y2="145" stroke="#1e293b" stroke-width="1.6" stroke-dasharray="5,4" marker-end="url(#open-arrow)"/>
    <text x="348" y="137" text-anchor="middle" class="small">&lt;&lt;uses&gt;&gt;</text>

    <!-- Service -> Slot / Ticket / Reservation -->
    <line x1="460" y1="262" x2="190" y2="330" stroke="#1e293b" stroke-width="1.5" marker-end="url(#open-arrow)"/>
    <text x="295" y="292" class="small">manages 0..*</text>

    <line x1="530" y1="262" x2="500" y2="330" stroke="#1e293b" stroke-width="1.5" marker-end="url(#open-arrow)"/>
    <text x="530" y="302" class="small">issues 0..*</text>

    <line x1="650" y1="262" x2="790" y2="330" stroke="#1e293b" stroke-width="1.5" marker-end="url(#open-arrow)"/>
    <text x="745" y="292" class="small">books 0..*</text>

    <!-- Ticket -> Payment -->
    <path d="M 635 510 L 660 510 L 660 558 L 945 558 L 945 450 L 965 450" fill="none" stroke="#1e293b" stroke-width="1.5" marker-end="url(#open-arrow)"/>
    <text x="820" y="550" text-anchor="middle" class="small">1 settled by 0..1</text>

    <!-- Slot - Ticket -->
    <line x1="305" y1="415" x2="360" y2="415" stroke="#1e293b" stroke-width="1.5"/>
    <text x="312" y="407" class="small">1</text>
    <text x="345" y="407" class="small">0..*</text>

    <!-- Vehicle -> Ticket -->
    <line x1="495" y1="580" x2="495" y2="518" stroke="#1e293b" stroke-width="1.5" marker-end="url(#open-arrow)"/>
    <text x="505" y="555" class="small">1 .. 0..*</text>
    </svg>"""
    return COMMON_HEAD + svg + COMMON_TAIL, w + 24, h + 24


DIAGRAMS = {
    "uml_use_case": build_use_case,
    "uml_sequence": build_sequence,
    "uml_state_machine": build_state_machine,
    "uml_activity": build_activity,
    "uml_class": build_class,
}


def main() -> None:
    browser = find_browser()
    for name, builder in DIAGRAMS.items():
        html, width, height = builder()
        html_path = ARTIFACTS / f"{name}.html"
        png_path = ARTIFACTS / f"{name}.png"
        html_path.write_text(html, encoding="utf-8")
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--window-size={width},{height}",
            "--force-device-scale-factor=2",
            f"--screenshot={png_path}",
            html_path.as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"Generated {png_path} ({width}x{height} @2x)")


if __name__ == "__main__":
    main()
