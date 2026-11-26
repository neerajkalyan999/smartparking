"""Build the Smart Parking Management System SDF Assignment Word (.docx) report."""

from __future__ import annotations

import subprocess
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
ARTIFACTS = ROOT / "artifacts"
OUT_DOCX = ROOT / "Smart_Parking_Management_System_SDF_Assignment.docx"

NAVY = RGBColor(0x0F, 0x17, 0x2A)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)
SLATE = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
GREEN = RGBColor(0x16, 0x65, 0x34)


def set_cell_bg(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="CBD5E1") -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def add_page_number_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p.add_run("Smart Parking Management System — SDF Assignment  |  Page ")
    r1.font.name = "Calibri"
    r1.font.size = Pt(9)
    r1.font.color.rgb = MUTED

    fld = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls("w"))
    p._p.append(fld)


def add_heading_1(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="4" w:color="1D4ED8"/></w:pBdr>'
    )
    pPr.append(pBdr)
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(15)
    run.font.bold = True
    run.font.color.rgb = NAVY


def add_heading_2(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(12)
    run.font.bold = True
    run.font.color.rgb = BLUE


def add_body(doc: Document, text: str, bold_prefix: str = "") -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Calibri"
        rb.font.size = Pt(10.5)
        rb.font.bold = True
        rb.font.color.rgb = NAVY
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.5)
    r.font.color.rgb = SLATE


def add_bullet(doc: Document, bold_prefix: str, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.12
    rb = p.add_run(bold_prefix)
    rb.font.name = "Calibri"
    rb.font.size = Pt(10.5)
    rb.font.bold = True
    rb.font.color.rgb = NAVY
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.5)
    r.font.color.rgb = SLATE


def add_styled_table(doc: Document, headers: list[str], rows: list[list[str]], col_widths: list[float]) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)

    hdr_cells = table.rows[0].cells
    for idx, text in enumerate(headers):
        cell = hdr_cells[idx]
        cell.width = Inches(col_widths[idx])
        set_cell_bg(cell, "0F172A")
        set_cell_margins(cell, 90, 90, 100, 100)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(9.5)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for r_idx, row in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            cell = row_cells[c_idx]
            cell.width = Inches(col_widths[c_idx])
            set_cell_bg(cell, bg)
            set_cell_margins(cell, 70, 70, 100, 100)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.1
            r = p.add_run(val)
            r.font.name = "Calibri"
            r.font.size = Pt(9.2)
            if c_idx == 0:
                r.font.bold = True
                r.font.color.rgb = NAVY
            elif val == "PASS":
                r.font.bold = True
                r.font.color.rgb = GREEN
            else:
                r.font.color.rgb = SLATE

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_figure(doc: Document, img_path: Path, caption: str, width_in: float = 6.35) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(img_path), width=Inches(width_in))

    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after = Pt(8)
    r = cp.add_run(caption)
    r.font.name = "Calibri"
    r.font.size = Pt(9.2)
    r.font.italic = True
    r.font.color.rgb = MUTED


def add_code_block(doc: Document, title: str, code_text: str, font_pt: float = 7.8) -> None:
    add_heading_2(doc, title)
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.5)
    set_cell_bg(cell, "F8FAFC")
    set_cell_margins(cell, 90, 90, 120, 120)
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(
        parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
            f'<w:left w:val="single" w:sz="16" w:space="0" w:color="2563EB"/>'
            f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
            f'<w:right w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
            f"</w:tcBorders>"
        )
    )
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.02
    r = p.add_run(code_text)
    r.font.name = "Consolas"
    r.font.size = Pt(font_pt)
    r.font.color.rgb = NAVY

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def build_cover_page(doc: Document) -> None:
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_top.paragraph_format.space_before = Pt(36)
    p_top.paragraph_format.space_after = Pt(6)
    r_course = p_top.add_run("SOFTWARE DEVELOPMENT FUNDAMENTALS (SDF) — TERM ASSIGNMENT")
    r_course.font.name = "Calibri"
    r_course.font.size = Pt(11)
    r_course.font.bold = True
    r_course.font.color.rgb = BLUE

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(18)
    p_title.paragraph_format.space_after = Pt(8)
    r_title = p_title.add_run("Smart Parking Management System\n(ParkIQ)")
    r_title.font.name = "Calibri"
    r_title.font.size = Pt(28)
    r_title.font.bold = True
    r_title.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(28)
    r_sub = p_sub.add_run(
        "Software Requirements Specification, UML 2.5 System Modeling,\n"
        "Python & SQLite Implementation, and Automated Verification Report"
    )
    r_sub.font.name = "Calibri"
    r_sub.font.size = Pt(12.5)
    r_sub.font.color.rgb = MUTED

    meta_rows = [
        ["Selected Scenario", "Smart Parking Management System"],
        ["Student Name", "[Enter Student Name]"],
        ["Roll Number / Student ID", "[Enter Roll Number]"],
        ["Course / Section", "Software Development Fundamentals (SDF)"],
        ["Submission Deadline", "28th November 2026"],
        ["Submission Date", "26th November 2026"],
        ["Technology Stack", "Python 3.14, SQLite 3, ThreadingHTTPServer, HTML5 / CSS3 / Vanilla JS"],
    ]
    add_styled_table(doc, ["Assignment Field", "Details"], meta_rows, [2.2, 4.3])

    p_note = doc.add_paragraph()
    p_note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_note.paragraph_format.space_before = Pt(24)
    rn = p_note.add_run(
        "Submitted in partial fulfillment of the SDF coursework requirements.\n"
        "All UML models, source modules, UI screenshots, and test executions were verified directly against the implemented system."
    )
    rn.font.name = "Calibri"
    rn.font.size = Pt(9.5)
    rn.font.italic = True
    rn.font.color.rgb = MUTED
    doc.add_page_break()


def run_live_tests() -> str:
    res = subprocess.run(
        ["python", "-m", "unittest", "tests/test_parking.py", "-v"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    # unittest writes verbosity output to stderr
    return (res.stdout + res.stderr).strip()


def main() -> None:
    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.85)
        section.right_margin = Inches(0.85)
        add_page_number_footer(section)

    build_cover_page(doc)

    # 1. Problem Statement
    add_heading_1(doc, "1. Problem Statement")
    add_body(
        doc,
        "Rapid urbanization and rising vehicle ownership have created severe parking bottlenecks across commercial complexes, "
        "campuses, hospitals, and transit hubs. Conventional parking lots still rely on paper tokens, manual barrier logs, and "
        "unstructured visual searching by drivers. This results in three compounding operational failures: (1) drivers waste "
        "significant time and fuel circulating aisles to locate an open bay—especially specialized bays such as Electric Vehicle (EV) "
        "charging spots or large SUV bays; (2) facility operators lack real-time occupancy visibility, leading to overbooking, "
        "unauthorized occupation of reserved slots, and revenue leakage from manual fee calculation errors; and (3) exit queues "
        "build up during peak hours due to slow cash-only billing."
    )
    add_body(
        doc,
        "To solve these challenges, the Smart Parking Management System (ParkIQ) provides an automated, database-backed software "
        "platform that manages multi-floor, multi-zone parking inventory in real time. It enforces vehicle-type compatibility during "
        "slot allocation, honors advance reservations, automates duration-based tariff calculation (including grace periods and daily "
        "caps), and exposes a unified web dashboard for attendants, drivers, and administrators."
    )

    # 2. Objectives
    add_heading_1(doc, "2. Objectives")
    add_bullet(doc, "Automated Slot Allocation: ", "Dynamically assign the lowest-floor, compatible available bay based on vehicle category (Motorcycle, Car, SUV, or EV) within milliseconds of arrival.")
    add_bullet(doc, "Real-Time Telemetry & Utilization Tracking: ", "Maintain a live color-coded map of all parking bays across zones and floors, tracking Available, Occupied, Reserved, and Maintenance states.")
    add_bullet(doc, "Advance Reservation Management: ", "Allow pre-booking of slots ahead of arrival, holding the bay exclusively and seamlessly converting confirmed bookings into active tickets at check-in.")
    add_bullet(doc, "Transparent & Error-Free Billing: ", "Automate fee calculation using configurable per-category hourly tariffs, a 15-minute grace period, ceiling-hour rounding, and maximum daily caps.")
    add_bullet(doc, "Persistent Auditability & Analytics: ", "Persist every vehicle, ticket, reservation, and digital payment (UPI/Card/Cash) inside an ACID-compliant SQLite relational database.")
    add_bullet(doc, "Rigorous Verification: ", "Validate all state transitions, business rules, and REST API endpoints through a repeatable automated test suite.")

    # 3. Stakeholders
    add_heading_1(doc, "3. Stakeholders")
    add_body(doc, "The following primary, operational, and external stakeholders interact with or govern the Smart Parking Management System:")
    add_styled_table(
        doc,
        ["Stakeholder", "Category", "Role & Responsibilities", "Key Expectations"],
        [
            ["Driver / Vehicle Owner", "Primary End User", "Views live slot availability, creates or cancels advance reservations, checks in/out, and settles parking fees.", "Fast bay assignment, fair grace-period billing, and clear digital receipts."],
            ["Parking Attendant", "Primary Operator", "Monitors the live slot map, handles walk-in check-ins, processes checkout payments, and assists drivers at gates.", "Sub-second UI response, zero double-booking, and clear error prompts."],
            ["System Administrator", "Internal / Governance", "Toggles bay maintenance states, configures vehicle tariff policies, and audits daily revenue & utilization metrics.", "Accurate revenue reporting, data integrity, and safe state guards."],
            ["Facility / Property Owner", "Business Sponsor", "Funds deployment and monitors parking throughput, EV charger utilization, and revenue optimization.", "Higher slot turnover, reduced queue congestion, and zero revenue leakage."],
            ["Gate & ANPR Hardware", "External System", "Captures license plate strings at entry/exit barriers and actuates boom barriers on check-in/checkout confirmation.", "Deterministic REST JSON integration and reliable status codes."],
            ["Payment Gateway (UPI/Card)", "External System", "Processes digital fee settlements at exit and returns payment confirmation identifiers.", "Idempotent checkout recording and auditable payment IDs."],
        ],
        [1.35, 1.05, 2.25, 1.85],
    )

    # 4. Functional and Non-Functional Requirements
    add_heading_1(doc, "4. Functional and Non-Functional Requirements")
    add_heading_2(doc, "4.1 Functional Requirements")
    add_styled_table(
        doc,
        ["ID", "Requirement", "Description", "Priority"],
        [
            ["FR-01", "Live Slot Map", "System shall display all parking slots grouped by zone and floor with real-time status badges (Available, Occupied, Reserved, Maintenance).", "High"],
            ["FR-02", "Vehicle Check-In", "System shall validate plate number and owner name, reject duplicate active tickets for the same plate, and allocate an available matching slot.", "High"],
            ["FR-03", "Reservation Check-In", "If a vehicle arriving at check-in holds a CONFIRMED reservation, the system shall assign its pre-reserved bay and mark the reservation CHECKED_IN.", "High"],
            ["FR-04", "Full-Lot Handling", "When no compatible slot is AVAILABLE, the system shall reject check-in with an informative error without mutating slot state.", "High"],
            ["FR-05", "Advance Reservation", "Users shall be able to reserve an available slot for 1–24 hours; the target slot transitions immediately to RESERVED.", "Medium"],
            ["FR-06", "Reservation Cancellation", "Cancelling a CONFIRMED reservation shall mark it CANCELLED and restore the associated slot back to AVAILABLE.", "Medium"],
            ["FR-07", "Tariff & Fee Engine", "Exit fee calculation shall apply a 15-minute grace period (₹0.00), round elapsed duration up to whole hours, and enforce per-type daily caps.", "High"],
            ["FR-08", "Vehicle Check-Out", "Checking out an ACTIVE ticket shall compute the final fee, record a Payment transaction, mark the ticket PAID, and release the slot.", "High"],
            ["FR-09", "Maintenance Control", "Administrators shall toggle AVAILABLE slots to MAINTENANCE (and back), while blocking maintenance on OCCUPIED or RESERVED bays.", "Medium"],
            ["FR-10", "Dashboard Metrics", "System shall aggregate total capacity, available count, occupancy percentage, active tickets, and cumulative settled revenue.", "Medium"],
        ],
        [0.65, 1.35, 3.75, 0.75],
    )

    add_heading_2(doc, "4.2 Non-Functional Requirements")
    add_styled_table(
        doc,
        ["ID", "Quality Attribute", "Specification & Target"],
        [
            ["NFR-01", "Performance", "API endpoints (/api/dashboard, /api/checkin, /api/checkout) shall respond in under 100 ms under normal facility load."],
            ["NFR-02", "Reliability & ACID Persistence", "All state mutations (slot update + ticket/payment insert) shall execute inside atomic SQLite transactions with foreign-key enforcement."],
            ["NFR-03", "Usability", "The web console shall provide color-coded status indicators, clear form labels, and instant toast feedback without page reloads."],
            ["NFR-04", "Data Integrity & Validation", "Plate numbers shall be normalized to uppercase; invalid durations, reversed timestamps, and double-checkouts shall be rejected cleanly."],
            ["NFR-05", "Maintainability", "Codebase shall follow a clean layered separation (models, database, service, HTTP transport, web UI) with type hints and unit tests."],
            ["NFR-06", "Portability", "Core application shall run cross-platform on Python 3.10+ using only the Python standard library and SQLite."],
        ],
        [0.7, 1.75, 4.05],
    )

    # 5. UML Diagrams
    add_heading_1(doc, "5. UML Diagrams")
    add_body(
        doc,
        "Five complementary UML 2.5 diagrams were designed to capture the functional scope, runtime message interactions, "
        "lifecycle state guards, workflow branching, and static object model of ParkIQ."
    )

    add_heading_2(doc, "5.1 Use Case Diagram")
    add_body(doc, "Illustrates system boundaries, human and hardware actors (Driver, Gate/ANPR Sensor, Parking Attendant, Payment Gateway, System Admin), and <<include>>/<<extend>> relationships.")
    add_figure(doc, ARTIFACTS / "uml_use_case.png", "Figure 5.1: UML Use Case Diagram for the Smart Parking Management System.")

    add_heading_2(doc, "5.2 Sequence Diagram")
    add_body(doc, "Depicts the chronological message exchange across WebDashboard, SmartParkingService, ParkingDatabase, and PaymentGateway for both reservation-backed and walk-in check-ins followed by exit settlement.")
    add_figure(doc, ARTIFACTS / "uml_sequence.png", "Figure 5.2: UML Sequence Diagram — Vehicle Check-In, Slot Allocation, and Check-Out Settlement.")

    add_heading_2(doc, "5.3 State Machine Diagram")
    add_body(doc, "Specifies permitted state transitions and guard conditions for (A) ParkingSlot and (B) ParkingTicket entities, preventing illegal transitions such as placing an occupied bay into maintenance.")
    add_figure(doc, ARTIFACTS / "uml_state_machine.png", "Figure 5.3: UML State Machine Diagram — ParkingSlot and ParkingTicket Lifecycles.")

    add_heading_2(doc, "5.4 Activity Diagram")
    add_body(doc, "Models the end-to-end operational workflow from arrival and plate scan through reservation checking, parallel slot/ticket updates (fork/join), grace-period evaluation, and digital payment.")
    add_figure(doc, ARTIFACTS / "uml_activity.png", "Figure 5.4: UML Activity Diagram — Automated Entry, Parking, and Checkout Flow.")

    add_heading_2(doc, "5.5 Class Diagram")
    add_body(doc, "Documents the implemented Python domain dataclasses, enumerations, database manager, and service facade along with association multiplicities.")
    add_figure(doc, ARTIFACTS / "uml_class.png", "Figure 5.5: UML Class Diagram — Implemented Domain Model and Service Layer.")

    # 6. Implementation & Source Code
    add_heading_1(doc, "6. System Implementation & Core Source Code")
    add_heading_2(doc, "6.1 Project Architecture")
    add_styled_table(
        doc,
        ["Module / Path", "Layer", "Responsibility"],
        [
            ["src/models.py", "Domain Layer", "Typed enums (VehicleType, SlotStatus, TicketStatus, ReservationStatus) and entity dataclasses."],
            ["src/database.py", "Persistence Layer", "SQLite schema creation, foreign-key transaction context manager, tariff and demo data seeding."],
            ["src/service.py", "Service Layer", "Core business logic: slot allocation, reservation handling, fee engine, maintenance guards, metrics."],
            ["src/server.py", "Transport / API Layer", "ThreadingHTTPServer serving JSON REST endpoints (/api/dashboard, /api/checkin, /api/checkout, /api/reservations) and static UI."],
            ["web/index.html, styles.css, app.js", "Presentation Layer", "Responsive live slot grid, KPI cards, tabbed check-in/reservation forms, and checkout actions."],
            ["tests/test_parking.py", "Verification Layer", "12 automated unit and HTTP API integration tests covering TC-01 through TC-12."],
        ],
        [1.95, 1.35, 3.2],
    )

    # Extract concise core service code (~105 lines) for clean 1.5-2 page listing
    service_lines = (ROOT / "src" / "service.py").read_text(encoding="utf-8").splitlines()
    # Include lines 1..158 (Tariff, Fee Engine, Check-In, Check-Out) so it fits cleanly across ~1.5-2 pages
    core_snippet = "\n".join(service_lines[:158])
    models_snippet = (ROOT / "src" / "models.py").read_text(encoding="utf-8").strip()

    add_code_block(
        doc,
        "6.2 Core Source Code Listing — src/models.py (Domain Entities & Enumerations)",
        models_snippet,
        font_pt=7.6,
    )
    add_code_block(
        doc,
        "6.3 Core Source Code Listing — src/service.py (Fee Engine, Check-In Allocation & Check-Out)",
        core_snippet,
        font_pt=7.6,
    )

    # 7. Implementation Screenshots
    add_heading_1(doc, "7. Implementation Screenshots")
    add_body(
        doc,
        "The screenshots below were captured directly from the live ParkIQ web application backed by SQLite3 during executed "
        "check-in, slot-allocation, and checkout workflows."
    )
    add_figure(
        doc,
        ARTIFACTS / "app_dashboard.png",
        "Figure 7.1: Live Parking Dashboard showing 18 slots across Zones A–C (2 floors), real-time KPI cards, tariff schedule, and active tickets.",
        width_in=6.4,
    )
    add_figure(
        doc,
        ARTIFACTS / "app_checkin.png",
        "Figure 7.2: Vehicle Check-In execution — Plate DL-04-CA-9988 automatically allocated to bay A-102 with live KPI and slot map updates.",
        width_in=6.4,
    )
    add_figure(
        doc,
        ARTIFACTS / "app_checkout_reserve.png",
        "Figure 7.3: Vehicle Check-Out & Advance Reservation view — Ticket TKT-1001 (A-101) settled via UPI (₹120.00), bay released to AVAILABLE, revenue updated to ₹420.00.",
        width_in=6.4,
    )

    # 8. Test Cases and Test Results
    add_heading_1(doc, "8. Test Cases and Test Results")
    add_heading_2(doc, "8.1 Test Case Specification")
    add_styled_table(
        doc,
        ["Test ID", "Scenario", "Input / Action", "Expected Output", "Status"],
        [
            ["TC-01", "Walk-in Slot Allocation", "Check in CAR DL-08-ZZ-1111", "Assigns lowest free CAR bay (A-102); status -> OCCUPIED", "PASS"],
            ["TC-02", "Duplicate Plate Guard", "Check in already-parked DL-01-AB-4321", "Raises ParkingError; no duplicate ticket created", "PASS"],
            ["TC-03", "Full-Lot Rejection", "Check in 2nd SUV when only 1 SUV bay free", "1st succeeds (B-105); 2nd raises ParkingError", "PASS"],
            ["TC-04", "Grace Period Billing", "Calculate CAR fee for 14-minute stay", "Returns ₹0.00 (within 15-min grace period)", "PASS"],
            ["TC-05", "Ceiling Hour & Daily Cap", "Calculate CAR fee for 2h10m and 12h00m", "Returns ₹120.00 (3h) and ₹320.00 (daily cap)", "PASS"],
            ["TC-06", "Checkout & Slot Release", "Check out TKT-1002 via UPI", "Ticket -> PAID, payment recorded, A-103 -> AVAILABLE", "PASS"],
            ["TC-07", "Double Checkout Guard", "Check out already-settled TKT-0998", "Raises ParkingError; prevents double billing", "PASS"],
            ["TC-08", "Reserved Arrival Check-In", "Reserve EV MH-02-EV-7777 then check in", "Claims pre-assigned bay B-102 cleanly", "PASS"],
            ["TC-09", "Cancel Reservation", "Cancel CONFIRMED reservation RES-501", "Reservation -> CANCELLED; bay A-104 -> AVAILABLE", "PASS"],
            ["TC-10", "Maintenance Guard", "Toggle maintenance on A-101 vs A-102", "Blocks occupied A-101; marks A-102 MAINTENANCE", "PASS"],
            ["TC-11", "Timestamp Validation", "Exit time 5 mins earlier than entry time", "Raises ParkingError for invalid time order", "PASS"],
            ["TC-12", "HTTP REST API Roundtrip", "POST /api/checkin then GET /api/dashboard", "Returns HTTP 201 + 200 JSON with 6 active tickets", "PASS"],
        ],
        [0.65, 1.35, 1.95, 1.95, 0.6],
    )

    test_output = run_live_tests()
    add_code_block(
        doc,
        "8.2 Automated Test Execution Results (python -m unittest tests/test_parking.py -v)",
        test_output,
        font_pt=7.5,
    )

    # 9. Conclusion
    add_heading_1(doc, "9. Conclusion")
    add_body(
        doc,
        "The Smart Parking Management System (ParkIQ) successfully demonstrates how structured software engineering—from "
        "stakeholder analysis and formal requirements specification to multi-view UML 2.5 modeling and transactional "
        "implementation—eliminates the inefficiencies of manual parking operations. By enforcing strict state-machine guards in "
        "SmartParkingService and atomic SQLite transactions in ParkingDatabase, the platform prevents double allocations, honors "
        "advance bookings, applies transparent grace-period and daily-cap tariffs, and surfaces live bay telemetry in a modern "
        "web console. All 12 automated unit and REST API integration tests executed cleanly with 100% pass rate."
    )
    add_body(
        doc,
        "Future enhancements include integrating hardware ultrasonic/LiDAR bay sensors over MQTT for physical occupancy "
        "detection, adding OpenCV/ANPR camera pipelines for automated license-plate recognition at entry gates, supporting "
        "kWh-based EV smart-charging metering, and deploying role-based JWT authentication for multi-site cloud management."
    )

    # 10. References
    add_heading_1(doc, "10. References")
    refs = [
        "[1] Object Management Group (OMG), \"OMG Unified Modeling Language (OMG UML), Version 2.5.1,\" Dec. 2017. [Online]. Available: https://www.omg.org/spec/UML/2.5.1",
        "[2] ISO/IEC/IEEE, \"ISO/IEC/IEEE 29148:2018 Systems and software engineering — Life cycle processes — Requirements engineering,\" IEEE Standards Association, 2018.",
        "[3] I. Sommerville, Software Engineering, 10th ed. Boston, MA, USA: Pearson, 2015.",
        "[4] Python Software Foundation, \"Python 3.14 Standard Library Documentation (sqlite3, http.server, unittest, dataclasses),\" 2026. [Online]. Available: https://docs.python.org/3/",
        "[5] SQLite Consortium, \"SQLite Documentation — Atomic Commit and Foreign Key Support,\" 2026. [Online]. Available: https://www.sqlite.org/docs.html",
        "[6] T. Lin, H. Rivano, and F. Le Mouel, \"A Survey of Smart Parking Solutions,\" IEEE Transactions on Intelligent Transportation Systems, vol. 18, no. 12, pp. 3229–3253, Dec. 2017.",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.first_line_indent = Inches(-0.25)
        r = p.add_run(ref)
        r.font.name = "Calibri"
        r.font.size = Pt(9.8)
        r.font.color.rgb = SLATE

    doc.save(OUT_DOCX)
    print(f"Saved Word document: {OUT_DOCX}")


if __name__ == "__main__":
    main()
