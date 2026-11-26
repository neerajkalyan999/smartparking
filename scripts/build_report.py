"""Build a comprehensive ~25-page Smart Parking Management System SDF Assignment Word (.docx) report."""

from __future__ import annotations

import subprocess
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
ARTIFACTS = ROOT / "artifacts"
OUT_DOCX = ROOT / "Smart_Parking_Management_System_SDF_Assignment.docx"
FALLBACK_DOCX = ROOT / "Smart_Parking_Management_System_SDF_Assignment_25Pages.docx"

LOGO_PATH = ARTIFACTS / "university_logo.png"

NAVY = RGBColor(0x0F, 0x17, 0x2A)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)
SLATE = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
GREEN = RGBColor(0x16, 0x65, 0x34)


def set_cell_bg(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110) -> None:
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


def _populate_header(header_obj, line1: str, line2: str, logo_width_in: float = 1.55) -> None:
    # Remove default empty paragraph so header starts flush at top
    first_p = header_obj.paragraphs[0]
    tbl = header_obj.add_table(rows=1, cols=2, width=Inches(6.8))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    left_cell, right_cell = tbl.rows[0].cells
    left_cell.width = Inches(2.4)
    right_cell.width = Inches(4.4)
    left_cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    right_cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    for c in (left_cell, right_cell):
        set_cell_margins(c, top=20, bottom=55, left=0, right=0)
        tcPr = c._tc.get_or_add_tcPr()
        tcPr.append(
            parse_xml(
                f'<w:tcBorders {nsdecls("w")}>'
                f'<w:top w:val="none"/><w:left w:val="none"/><w:right w:val="none"/>'
                f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
                f"</w:tcBorders>"
            )
        )

    lp = left_cell.paragraphs[0]
    lp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    lp.paragraph_format.space_before = Pt(0)
    lp.paragraph_format.space_after = Pt(0)
    lp.add_run().add_picture(str(LOGO_PATH), width=Inches(logo_width_in))

    rp = right_cell.paragraphs[0]
    rp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rp.paragraph_format.space_before = Pt(0)
    rp.paragraph_format.space_after = Pt(0)
    rp.paragraph_format.line_spacing = 1.12
    r1 = rp.add_run(line1 + "\n")
    r1.font.name = "Calibri"
    r1.font.size = Pt(9.5)
    r1.font.bold = True
    r1.font.color.rgb = NAVY

    r2 = rp.add_run(line2)
    r2.font.name = "Calibri"
    r2.font.size = Pt(9.0)
    r2.font.bold = True
    r2.font.color.rgb = BLUE

    # Remove the initial blank paragraph safely
    first_p._element.getparent().remove(first_p._element)


def add_header_footer(section) -> None:
    section.different_first_page_header_footer = True

    # First page header (Cover page)
    _populate_header(
        section.first_page_header,
        "Faculty of Engineering & Technology",
        "Department of Computer Science & Engineering",
        logo_width_in=1.6,
    )

    # Remaining pages header (Pages 2+)
    _populate_header(
        section.header,
        "Department of Computer Science & Engineering",
        "ParkIQ Project Report",
        logo_width_in=1.5,
    )

    # Black page border on the first page ONLY
    sectPr = section._sectPr
    pgBorders = parse_xml(
        f'<w:pgBorders {nsdecls("w")} w:display="firstPage" w:offsetFrom="page">'
        f'<w:top w:val="single" w:sz="16" w:space="18" w:color="000000"/>'
        f'<w:left w:val="single" w:sz="16" w:space="18" w:color="000000"/>'
        f'<w:bottom w:val="single" w:sz="16" w:space="18" w:color="000000"/>'
        f'<w:right w:val="single" w:sz="16" w:space="18" w:color="000000"/>'
        f"</w:pgBorders>"
    )
    sectPr.append(pgBorders)

    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p.add_run("Ramaiah University of Applied Sciences — Department of Computer Science & Engineering  |  Page ")
    r1.font.name = "Calibri"
    r1.font.size = Pt(8.5)
    r1.font.color.rgb = MUTED
    fld = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls("w"))
    p._p.append(fld)


def add_heading_1(doc: Document, text: str, page_break: bool = False) -> None:
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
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


def add_heading_3(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(10.8)
    run.font.bold = True
    run.font.color.rgb = NAVY


def add_body(doc: Document, text: str, bold_prefix: str = "") -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4.0)
    p.paragraph_format.line_spacing = 1.12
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
    p.paragraph_format.space_after = Pt(3.5)
    p.paragraph_format.line_spacing = 1.15
    rb = p.add_run(bold_prefix)
    rb.font.name = "Calibri"
    rb.font.size = Pt(10.3)
    rb.font.bold = True
    rb.font.color.rgb = NAVY
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.3)
    r.font.color.rgb = SLATE


def add_callout(doc: Document, title: str, text: str) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.6)
    set_cell_bg(cell, "EFF6FF")
    set_cell_margins(cell, 100, 100, 140, 140)
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(
        parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="4" w:space="0" w:color="BFDBFE"/>'
            f'<w:left w:val="single" w:sz="18" w:space="0" w:color="1D4ED8"/>'
            f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="BFDBFE"/>'
            f'<w:right w:val="single" w:sz="4" w:space="0" w:color="BFDBFE"/>'
            f"</w:tcBorders>"
        )
    )
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    rt = p.add_run(title + "\n")
    rt.font.name = "Calibri"
    rt.font.size = Pt(10.5)
    rt.font.bold = True
    rt.font.color.rgb = BLUE
    rb = p.add_run(text)
    rb.font.name = "Calibri"
    rb.font.size = Pt(10)
    rb.font.color.rgb = SLATE
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_hyperlink(paragraph, url: str, text: str, font_size_pt: float = 9.2) -> None:
    part = paragraph.part
    r_id = part.relate_to(url, RT.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), "Calibri")
    rFonts.set(qn("w:hAnsi"), "Calibri")
    rPr.append(rFonts)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(font_size_pt * 2)))
    rPr.append(sz)
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "1D4ED8")
    rPr.append(color)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rPr.append(u)
    new_run.append(rPr)
    t = OxmlElement("w:t")
    t.text = text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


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
            set_cell_margins(cell, 75, 75, 100, 100)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            if val.startswith(("http://", "https://")):
                add_hyperlink(p, val, val, font_size_pt=9.2)
            else:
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


def add_code_block(doc: Document, title: str, code_text: str, font_pt: float = 7.6) -> None:
    add_heading_2(doc, title)
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.6)
    set_cell_bg(cell, "F8FAFC")
    set_cell_margins(cell, 85, 85, 115, 115)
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
    p_top.paragraph_format.space_before = Pt(12)
    p_top.paragraph_format.space_after = Pt(4)
    r_course = p_top.add_run("SOFTWARE DEVELOPMENT FUNDAMENTALS (SDF) — TERM ASSIGNMENT REPORT")
    r_course.font.name = "Calibri"
    r_course.font.size = Pt(11)
    r_course.font.bold = True
    r_course.font.color.rgb = BLUE

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(10)
    p_title.paragraph_format.space_after = Pt(6)
    r_title = p_title.add_run("Smart Parking Management System\n(ParkIQ)")
    r_title.font.name = "Calibri"
    r_title.font.size = Pt(26)
    r_title.font.bold = True
    r_title.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(16)
    r_sub = p_sub.add_run(
        "Comprehensive Software Engineering Report: Problem Analysis, Stakeholder Modeling,\n"
        "Requirements Specification, UML 2.5 Architecture, Implementation, and Verification"
    )
    r_sub.font.name = "Calibri"
    r_sub.font.size = Pt(12)
    r_sub.font.color.rgb = MUTED

    meta_rows = [
        ["Selected Scenario", "Smart Parking Management System (ParkIQ)"],
        ["Student Name", "[Enter Student Name]"],
        ["Roll Number / Student ID", "[Enter Roll Number]"],
        ["Course & Code", "Software Development Fundamentals (SDF)"],
        ["Submission Deadline", "28th November 2026"],
        ["Date of Submission", "26th November 2026"],
        ["Currency & Tariff Region", "Indian Rupees (INR / ₹) — Multi-Category Urban Facility"],
        ["Technology Stack", "Python 3.14, SQLite 3, ThreadingHTTPServer, HTML5 / CSS3 / JavaScript"],
        ["GitHub Repository", "https://github.com/neerajkalyan999/smartparking"],
        ["Live Public Demo URL", "https://neerajkalyan999.github.io/smartparking/"],
    ]
    add_styled_table(doc, ["Assignment Metadata", "Details"], meta_rows, [2.2, 4.4])

    add_callout(
        doc,
        "Executive Abstract",
        "ParkIQ is a full-stack Smart Parking Management System engineered to automate multi-zone, multi-floor "
        "vehicle parking operations. It eliminates manual paper ticketing, enforces strict vehicle-to-bay compatibility "
        "(Motorcycle, Car, SUV, EV), supports advance reservations, computes transparent duration-based fees in Indian "
        "Rupees (₹) with a 15-minute grace period and daily caps, and persists transactional state in an ACID-compliant "
        "SQLite3 relational database. All 12 automated unit and API tests pass cleanly.",
    )
    doc.add_page_break()


def build_toc_page(doc: Document) -> None:
    add_heading_1(doc, "Table of Contents & Artifact Index")
    add_body(
        doc,
        "This report follows standard Software Development Lifecycle (SDLC) documentation practices aligned with "
        "ISO/IEC/IEEE 29148:2018 and OMG UML 2.5.1. All diagrams, source listings, screenshots, and test executions "
        "correspond directly to the verified ParkIQ codebase.",
    )
    toc_rows = [
        ["Section 1", "Problem Statement, Urban Context & Operational Gaps", "Pages 3–4"],
        ["Section 2", "System Objectives, Success KPIs & Project Scope", "Pages 5–6"],
        ["Section 3", "Stakeholder Analysis, Power-Interest Matrix & Responsibilities", "Pages 7–8"],
        ["Section 4", "Functional & Non-Functional Requirements + Database Schema", "Pages 9–12"],
        ["Section 5", "UML 2.5 System Modeling (Use Case, Sequence, State, Activity, Class)", "Pages 13–18"],
        ["Section 6", "System Architecture, REST API Specification & Core Source Code", "Pages 19–21"],
        ["Section 7", "Implementation Screenshots & Interactive Workflow Walkthrough", "Pages 22–23"],
        ["Section 8", "Verification Strategy, Test Cases (TC-01–TC-12) & Execution Logs", "Page 24"],
        ["Section 9 & 10", "Conclusion, Future Roadmap & IEEE References", "Page 25"],
    ]
    add_styled_table(doc, ["Section", "Title & Coverage", "Target Location"], toc_rows, [1.2, 4.1, 1.3])

    add_heading_2(doc, "List of Figures & Technical Tables")
    fig_rows = [
        ["Figure 5.1", "UML Use Case Diagram — Actors, Boundary, <<include>> & <<extend>> Flows"],
        ["Figure 5.2", "UML Sequence Diagram — Walk-In / Reserved Check-In & Exit Settlement"],
        ["Figure 5.3", "UML State Machine Diagram — ParkingSlot & ParkingTicket Lifecycles"],
        ["Figure 5.4", "UML Activity Diagram — Automated Entry, Fork/Join Updates & Billing"],
        ["Figure 5.5", "UML Class Diagram — Domain Dataclasses, Enums & Service Relationships"],
        ["Figure 7.1", "Live ParkIQ Dashboard — KPI Telemetry, Zone A–C Map & INR Tariff Schedule"],
        ["Figure 7.2", "Vehicle Check-In Execution — Automated Allocation of Bay A-102"],
        ["Figure 7.3", "Vehicle Check-Out & Advance Reservation — UPI Settlement (₹120.00) & Bay Release"],
    ]
    add_styled_table(doc, ["Figure ID", "Description"], fig_rows, [1.3, 5.3])


def run_live_tests() -> str:
    res = subprocess.run(
        ["python", "-m", "unittest", "tests/test_parking.py", "-v"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    return (res.stdout + res.stderr).strip()


def main() -> None:
    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(0.92)
        section.bottom_margin = Inches(0.68)
        section.left_margin = Inches(0.85)
        section.right_margin = Inches(0.85)
        section.header_distance = Inches(0.28)
        section.footer_distance = Inches(0.30)
        add_header_footer(section)

    build_cover_page(doc)
    build_toc_page(doc)

    # ------------------------------------------------------------------
    # SECTION 1: PROBLEM STATEMENT
    # ------------------------------------------------------------------
    add_heading_1(doc, "1. Problem Statement", page_break=True)
    add_heading_2(doc, "1.1 Urban Mobility Context & Parking Bottlenecks")
    add_body(
        doc,
        "Rapid urbanization, commercial expansion, and rising private vehicle ownership across Indian metropolitan "
        "cities have turned parking management into a critical infrastructure challenge. In high-density shopping "
        "malls, corporate IT parks, university campuses, hospitals, and metro transit hubs, hundreds of vehicles "
        "arrive and depart every hour across multi-level parking structures. Despite the scale of these facilities, "
        "a vast majority of parking lots still rely on manual paper tokens, hand-written entry ledgers, or disconnected "
        "spreadsheet trackers operated by gate attendants."
    )
    add_body(
        doc,
        "Manual parking administration breaks down quickly during peak traffic windows. Incoming drivers receive no "
        "upfront guidance regarding which floor or zone currently holds a free bay matching their vehicle dimensions. "
        "Consequently, motorists spend 10 to 20 minutes circulating narrow basement aisles—burning fuel unnecessarily, "
        "increasing indoor carbon emissions, and causing secondary traffic queues that spill onto adjacent public roads. "
        "Specialized parking inventory, such as dedicated Electric Vehicle (EV) charging bays or oversized SUV spaces, "
        "frequently suffers from misallocation when standard cars occupy EV bays or motorcycles block full-sized bays."
    )

    add_heading_2(doc, "1.2 Operational, Financial & Technical Pain Points")
    add_bullet(
        doc,
        "Zero Real-Time Occupancy Visibility: ",
        "Gate attendants cannot instantly tell how many bays remain open per vehicle class across Floor 1 and Floor 2, leading either to premature 'Lot Full' signs while empty bays sit unused or to overcrowding inside basement levels."
    )
    add_bullet(
        doc,
        "Reservation Conflicts & Double-Allocation: ",
        "Without transactional locking, pre-booked VIP or advance-reserved bays are routinely taken by walk-in drivers, causing customer disputes and lost trust."
    )
    add_bullet(
        doc,
        "Manual Billing Errors & Revenue Leakage: ",
        "Calculating elapsed durations manually—especially across grace periods (e.g., 15-minute drop-offs), ceiling-hour rounding, and maximum daily caps—introduces human arithmetic mistakes, exit-gate delays, and unrecorded cash leakage."
    )
    add_bullet(
        doc,
        "Unsafe Maintenance Handling: ",
        "When lighting, barrier sensors, or EV chargers undergo repair, paper systems cannot cleanly exclude maintenance bays from allocation pools without risking accidental assignment to an active vehicle."
    )
    add_bullet(
        doc,
        "Absence of Audit Trails & Utilization Analytics: ",
        "Facility managers lack structured historical payment logs, occupancy percentages, and category-wise revenue telemetry needed to optimize tariff schedules or plan EV charger expansion."
    )

    add_heading_2(doc, "1.3 Proposed Solution Overview (ParkIQ)")
    add_body(
        doc,
        "To resolve these operational gaps systematically, this project designs, models, and implements the Smart Parking "
        "Management System (ParkIQ)—a modular, database-backed web application written in Python 3.14 and SQLite3 with "
        "a responsive HTML5/CSS3/JavaScript console. ParkIQ enforces deterministic vehicle-to-slot matching, honors "
        "confirmed advance reservations ahead of walk-in allocation, computes exact tariffs in Indian Rupees (₹), "
        "supports digital UPI/Card/Cash checkout receipts, and exposes live bay telemetry for instant decision-making."
    )
    add_styled_table(
        doc,
        ["Problem Dimension", "Legacy Manual Process", "ParkIQ Automated Capability"],
        [
            ["Slot Discovery", "Blind cruising across floors (~12–18 min search)", "Deterministic allocation of lowest floor/zone matching bay in <10 ms"],
            ["Reservation Integrity", "Cones or sticky notes; frequent walk-in conflicts", "Atomic RESERVED state in SQLite; claimed automatically by plate at check-in"],
            ["Billing Accuracy", "Mental math or manual calculator at exit gate", "Rule-driven fee engine: 15-min grace (₹0.00), ceiling hours, daily caps"],
            ["Maintenance Safety", "Verbal instructions between shift attendants", "Strict state guard blocking maintenance on OCCUPIED or RESERVED slots"],
            ["Audit & Reporting", "End-of-day cash tally with missing receipts", "Immutable Payment records linked 1:1 to PAID ParkingTickets"],
        ],
        [1.4, 2.4, 2.8],
    )

    # ------------------------------------------------------------------
    # SECTION 2: OBJECTIVES & SCOPE
    # ------------------------------------------------------------------
    add_heading_1(doc, "2. Objectives & Project Scope")
    add_heading_2(doc, "2.1 Core Engineering & Functional Objectives")
    add_body(
        doc,
        "The primary goal of the Smart Parking Management System is to deliver a reliable, zero-ambiguity software "
        "backbone for multi-zone parking operations. The system is engineered around six concrete objectives:"
    )
    add_bullet(
        doc,
        "O1 — Deterministic Vehicle-Compatible Slot Allocation: ",
        "Automatically assign incoming vehicles (Motorcycle, Car, SUV, EV) to the lowest-numbered available bay on the lowest floor supporting that vehicle type, minimizing driving distance inside the garage."
    )
    add_bullet(
        doc,
        "O2 — Seamless Advance Reservation Lifecycle: ",
        "Enable drivers or attendants to reserve compatible slots 1 to 24 hours in advance, holding the bay in RESERVED status and automatically matching the driver's license plate upon arrival."
    )
    add_bullet(
        doc,
        "O3 — Transparent, Policy-Driven INR (₹) Fee Engine: ",
        "Eliminate billing disputes by computing fees strictly from persisted entry/exit timestamps using category-specific hourly rates (₹20/hr Motorcycle, ₹40/hr Car, ₹55/hr SUV, ₹60/hr EV), a universal 15-minute grace period, ceiling-hour rounding, and daily maximum caps."
    )
    add_bullet(
        doc,
        "O4 — Real-Time Telemetry Dashboard: ",
        "Provide an intuitive single-page web interface displaying live KPI metrics (Total Slots, Available Now, Occupied/Reserved count, Utilization %, Active Tickets, Today's Revenue in ₹) alongside an interactive color-coded bay grid."
    )
    add_bullet(
        doc,
        "O5 — Transactional Data Integrity: ",
        "Ensure all state transitions (Check-In, Check-Out, Reserve, Cancel, Maintenance Toggle) execute inside ACID-compliant SQLite transactions with foreign-key constraints, preventing orphaned tickets or inconsistent bay states."
    )
    add_bullet(
        doc,
        "O6 — Comprehensive Automated Verification: ",
        "Prove system correctness with an automated unit and HTTP API integration test suite achieving 100% pass rate across boundary values, negative guards, and end-to-end persistence."
    )

    add_heading_2(doc, "2.2 Measurable Key Performance Indicators (KPIs)")
    add_styled_table(
        doc,
        ["Objective ID", "KPI Metric", "Target Benchmark", "Verification Method"],
        [
            ["O1", "Slot Allocation Latency", "< 50 ms per check-in API request", "Automated API roundtrip timing & SQLite indexing"],
            ["O2", "Double-Booking Incidents", "0 duplicate active tickets or overlapping bookings", "Unit tests TC-02 & TC-08 guard assertions"],
            ["O3", "Billing Calculation Accuracy", "100% adherence to grace period & daily cap rules", "Unit tests TC-04, TC-05 & TC-11 boundary tests"],
            ["O4", "Dashboard Refresh Responsiveness", "Instant UI DOM update without full page reload", "Browser UI verification & screenshot capture"],
            ["O5", "Crash Recovery & Durability", "Zero data loss across server restarts", "SQLite WAL/commit persistence verification"],
            ["O6", "Automated Test Pass Rate", "12 / 12 test cases passing (100%)", "Execution of python -m unittest tests/test_parking.py"],
        ],
        [0.9, 1.7, 2.0, 2.0],
    )

    add_heading_2(doc, "2.3 System Scope & Boundaries")
    add_body(
        doc,
        "In Scope (Current Release): Multi-zone/multi-floor bay inventory (Zones A, B, and C across Floors 1 and 2; 18 seeded "
        "bays including EV-charger bays), walk-in check-in, advance slot reservations, reservation cancellation, automated "
        "tariff computation in Indian Rupees (₹), digital checkout settlement (UPI/Card/Cash), bay maintenance toggling, "
        "REST JSON API, local SQLite persistence, and static GitHub Pages browser-storage demo mode."
    )
    add_body(
        doc,
        "Out of Scope (Future Phases): Physical hardware drivers for boom-barrier relays, real-time RTSP video stream "
        "decoding for ANPR cameras, external payment gateway PCI-DSS merchant webhook callbacks, and SMS/WhatsApp OTP "
        "notifications. However, the system's clean REST JSON interface is explicitly structured so hardware gateways "
        "and payment microservices can integrate with zero changes to core domain logic."
    )

    # ------------------------------------------------------------------
    # SECTION 3: STAKEHOLDERS
    # ------------------------------------------------------------------
    add_heading_1(doc, "3. Stakeholders")
    add_heading_2(doc, "3.1 Stakeholder Identification & Classification")
    add_body(
        doc,
        "Successful software engineering requires balancing the needs of end users, facility operators, technical "
        "administrators, business sponsors, and external hardware/payment ecosystems. Six distinct stakeholder groups "
        "interact directly or indirectly with ParkIQ."
    )
    add_styled_table(
        doc,
        ["Stakeholder", "Type", "Primary Responsibilities & Touchpoints", "Core Value / Expectations"],
        [
            ["Driver / Vehicle Owner", "Primary User", "Checks live slot availability, creates or cancels advance bookings, checks in at gate, pays fee at exit.", "Minimal search time, guaranteed reserved slot, transparent ₹ billing & digital receipt."],
            ["Parking Attendant", "Primary Operator", "Operates the ParkIQ console at entry/exit booths, assists walk-in motorists, triggers check-out & barrier release.", "Single-screen clarity, instant toast feedback, zero ambiguity on slot assignments."],
            ["System Administrator", "Internal Governance", "Configures vehicle tariff policies, flags faulty bays under MAINTENANCE, audits payment & ticket logs.", "Safe state-machine guards that prevent disrupting occupied bays; clean audit history."],
            ["Facility / Mall Owner", "Business Sponsor", "Finances parking infrastructure, reviews occupancy utilization % and daily revenue KPIs.", "Maximized slot turnover, elimination of cash leakage, EV bay monetization."],
            ["Gate & ANPR Sensors", "External Hardware", "Reads license plates via optical cameras and actuates entry/exit boom barriers upon API approval.", "Deterministic HTTP status codes (201/200/400) and structured JSON payloads."],
            ["Payment Gateway (UPI/Card)", "External Service", "Authorizes digital UPI, debit/credit card, or FASTag transactions during check-out.", "Accurate fee calculation, unique payment reference tracking, and atomic settlement."],
        ],
        [1.35, 1.0, 2.25, 2.0],
    )

    add_heading_2(doc, "3.2 Power–Interest & RACI Responsibility Matrix")
    add_body(
        doc,
        "To clarify operational governance across system workflows, the RACI matrix below maps Responsible (R), "
        "Accountable (A), Consulted (C), and Informed (I) roles across key Smart Parking lifecycle activities:"
    )
    add_styled_table(
        doc,
        ["System Activity", "Driver", "Attendant", "System Admin", "Facility Owner", "Payment Gateway"],
        [
            ["Advance Slot Reservation", "R", "I", "A", "I", "—"],
            ["Walk-In Check-In & Allocation", "C", "R", "A", "I", "—"],
            ["Tariff Policy Configuration", "I", "C", "R / A", "C", "—"],
            ["Exit Fee Settlement & Receipt", "R", "R", "A", "I", "R (Auth)"],
            ["Maintenance Slot Isolation", "I", "C", "R / A", "I", "—"],
            ["Daily Revenue & Audit Review", "—", "C", "R", "A", "C"],
        ],
        [1.9, 0.85, 0.95, 1.0, 1.0, 0.9],
    )
    add_callout(
        doc,
        "Stakeholder Alignment Insight",
        "Notice how System Administrators hold ultimate Accountability (A) for state integrity and tariff configuration, "
        "while Drivers and Attendants act as primary execution triggers (R) for check-in, reservation, and checkout flows. "
        "Separating operator actions from administrative maintenance prevents accidental bay lockouts during rush hours.",
    )

    # ------------------------------------------------------------------
    # SECTION 4: REQUIREMENTS & DATABASE SCHEMA
    # ------------------------------------------------------------------
    add_heading_1(doc, "4. Functional & Non-Functional Requirements", page_break=True)
    add_heading_2(doc, "4.1 Functional Requirements Catalog (FR-01 to FR-12)")
    add_body(
        doc,
        "All functional requirements below are directly implemented in SmartParkingService (src/service.py), exposed via "
        "the HTTP server (src/server.py), and surfaced in the ParkIQ web console (web/index.html & web/app.js)."
    )
    add_styled_table(
        doc,
        ["Req ID", "Feature Name", "Detailed Behavioral Specification", "Priority"],
        [
            ["FR-01", "Live Zone/Floor Map", "Display all parking bays grouped by Zone and Floor with live status tags: AVAILABLE (green), OCCUPIED (red), RESERVED (amber), MAINTENANCE (slate), plus EV charger icon.", "High"],
            ["FR-02", "Walk-In Check-In", "Accept license plate, vehicle type, owner name, and optional phone; normalize plate to uppercase; reject missing fields or duplicate active tickets.", "High"],
            ["FR-03", "Best-Fit Slot Allocation", "Query AVAILABLE slots matching requested vehicle_type ordered by ascending floor and slot_id; transition assigned slot to OCCUPIED and issue ACTIVE ticket.", "High"],
            ["FR-04", "Reservation Priority Claim", "During check-in, detect any CONFIRMED reservation for the arriving plate, transition reservation to CHECKED_IN, and assign the held bay.", "High"],
            ["FR-05", "Lot-Full Rejection", "When zero AVAILABLE slots match the vehicle type (and no reservation exists), throw ParkingError with HTTP 400 without mutating database state.", "High"],
            ["FR-06", "Advance Reservation", "Allow booking an AVAILABLE matching bay for 1–24 hours ahead; transition slot to RESERVED and store start/end timestamps.", "Medium"],
            ["FR-07", "Reservation Cancellation", "Allow cancelling a CONFIRMED reservation; mark reservation CANCELLED and restore the held bay back to AVAILABLE.", "Medium"],
            ["FR-08", "INR Tariff & Fee Engine", "Compute parking fee from elapsed minutes: return ₹0.00 within 15-min grace period; otherwise apply ceil(mins/60) * hourly_rate capped at daily_cap.", "High"],
            ["FR-09", "Check-Out & Payment", "Settle an ACTIVE ticket, insert a Payment record (UPI/CARD/CASH), mark ticket PAID with exit_time and amount_due, and release slot to AVAILABLE.", "High"],
            ["FR-10", "Double-Checkout Guard", "Reject check-out requests for unknown ticket IDs or tickets already in PAID/CANCELLED state.", "High"],
            ["FR-11", "Maintenance Control", "Allow toggling AVAILABLE bays to MAINTENANCE and back; strictly block toggling bays currently OCCUPIED or RESERVED.", "Medium"],
            ["FR-12", "Live KPI Analytics", "Compute total capacity, available count, occupied+reserved count, occupancy %, active ticket count, and cumulative ₹ revenue.", "Medium"],
        ],
        [0.65, 1.3, 3.85, 0.8],
    )

    add_heading_2(doc, "4.2 Detailed Tariff Policy Schedule (Indian Rupees — INR)")
    add_body(
        doc,
        "ParkIQ enforces deterministic, transparent pricing configured in the tariffs table and seeded automatically on "
        "database initialization. Every category includes a 15-minute drop-off/pick-up grace period at ₹0.00."
    )
    add_styled_table(
        doc,
        ["Vehicle Category", "Zone Allocation", "Hourly Rate (₹)", "Grace Period", "Daily Cap (₹)", "Example 2h 15m Stay"],
        [
            ["MOTORCYCLE", "Zone C (Floor 2)", "₹20.00 / hr", "15 minutes", "₹160.00", "₹60.00 (3 billable hrs)"],
            ["CAR", "Zone A (Floor 1) & C", "₹40.00 / hr", "15 minutes", "₹320.00", "₹120.00 (3 billable hrs)"],
            ["SUV", "Zone B (Floor 1)", "₹55.00 / hr", "15 minutes", "₹440.00", "₹165.00 (3 billable hrs)"],
            ["EV (Electric)", "Zone B (Floor 1, ⚡)", "₹60.00 / hr", "15 minutes", "₹480.00", "₹180.00 (3 billable hrs)"],
        ],
        [1.15, 1.35, 1.0, 0.9, 0.95, 1.25],
    )

    add_heading_2(doc, "4.3 Non-Functional Requirements (NFR-01 to NFR-08)")
    add_styled_table(
        doc,
        ["NFR ID", "Quality Attribute", "Detailed Requirement & Measurable Target"],
        [
            ["NFR-01", "Response Time & Performance", "All local REST endpoints (/api/dashboard, /api/checkin, /api/checkout) must process and respond within 100 ms under standard load."],
            ["NFR-02", "ACID Transaction Safety", "Every multi-table mutation (e.g., ticket creation + slot status update + reservation update) executes inside an atomic SQLite transaction with automatic rollback on exception."],
            ["NFR-03", "Referential Integrity", "SQLite PRAGMA foreign_keys = ON is enforced on every connection to guarantee tickets and payments always reference valid slots and tickets."],
            ["NFR-04", "Usability & Feedback", "The dashboard uses accessible color-coded states, intuitive tabbed workflows, and auto-dismissing toast alerts for both success and validation errors."],
            ["NFR-05", "Input Validation & Hygiene", "License plates are stripped and uppercased; invalid durations (<1 or >24 hours) and reversed timestamps (exit < entry) raise explicit ParkingError messages."],
            ["NFR-06", "Maintainability & Modularity", "Clean separation of concerns across models, database, service, HTTP transport, and UI layers with full Python type annotations."],
            ["NFR-07", "Zero-Dependency Portability", "Backend executes natively on Windows, macOS, and Linux with Python 3.10+ standard library only (no third-party pip packages required at runtime)."],
            ["NFR-08", "Dual-Mode Availability", "Frontend seamlessly degrades to browser localStorage mode when deployed on static hosts like GitHub Pages without a Python backend."],
        ],
        [0.7, 1.7, 4.2],
    )

    add_heading_2(doc, "4.4 Relational Database Schema Specification (SQLite3)")
    add_body(
        doc,
        "The persistence layer in src/database.py defines six normalized relational tables. Primary keys, foreign keys, "
        "and default constraints ensure consistency across facility restarts:"
    )
    add_styled_table(
        doc,
        ["Table Name", "Primary Key", "Key Columns & Types", "Foreign Keys & Integrity Constraints"],
        [
            ["tariffs", "vehicle_type (TEXT)", "hourly_rate REAL, grace_minutes INTEGER, daily_cap REAL", "NOT NULL constraints; seeded with 4 vehicle tiers"],
            ["parking_slots", "slot_id (TEXT)", "zone TEXT, floor INTEGER, supported_type TEXT, status TEXT, has_ev_charger INTEGER", "Default status 'AVAILABLE'; 18 seeded bays (A-101..C-206)"],
            ["vehicles", "plate_number (TEXT)", "vehicle_type TEXT, owner_name TEXT, phone TEXT", "Normalized uppercase plate_number"],
            ["parking_tickets", "ticket_id (TEXT)", "plate_number, vehicle_type, slot_id, entry_time, exit_time, amount_due, status", "FOREIGN KEY (slot_id) REFERENCES parking_slots(slot_id)"],
            ["reservations", "reservation_id (TEXT)", "plate_number, vehicle_type, slot_id, owner_name, start_time, end_time, status", "FOREIGN KEY (slot_id) REFERENCES parking_slots(slot_id)"],
            ["payments", "payment_id (TEXT)", "ticket_id TEXT, amount REAL, method TEXT, paid_at TEXT", "FOREIGN KEY (ticket_id) REFERENCES parking_tickets(ticket_id)"],
        ],
        [1.15, 1.25, 2.2, 2.0],
    )

    # ------------------------------------------------------------------
    # SECTION 5: UML DIAGRAMS (EACH ON ITS OWN FOCUSED PAGE/SECTION)
    # ------------------------------------------------------------------
    add_heading_1(doc, "5. System Design & UML 2.5 Modeling", page_break=True)
    add_body(
        doc,
        "To capture both behavioral dynamics and structural architecture prior to implementation, five complementary "
        "Unified Modeling Language (UML 2.5.1) diagrams were authored. Each diagram below aligns directly with the "
        "classes, states, and API routes implemented in ParkIQ."
    )

    add_heading_2(doc, "5.1 Use Case Diagram")
    add_body(
        doc,
        "The Use Case Diagram defines the system boundary of ParkIQ and maps five external actors—Driver, Gate / ANPR "
        "Sensor, Parking Attendant, Payment Gateway, and System Admin—to eight core functional use cases. Mandatory "
        "sub-steps are modeled using <<include>> stereotypes (e.g., Check-In always includes Verify Slot Availability; "
        "Check-Out always includes Process Digital Payment), whereas optional flows like Cancel Reservation extend "
        "Reserve Parking Slot via <<extend>>."
    )
    add_figure(doc, ARTIFACTS / "uml_use_case.png", "Figure 5.1: UML 2.5 Use Case Diagram — Actors, System Boundary, <<include>> and <<extend>> Relationships.", width_in=5.8)
    add_styled_table(
        doc,
        ["Actor", "Associated Use Cases", "Operational Trigger"],
        [
            ["Driver", "View Live Slot Availability, Reserve Slot, Check-In, Check-Out", "Web browser or gate arrival"],
            ["Gate / ANPR Sensor", "Vehicle Check-In & Slot Allocation", "Automated plate capture at entry lane"],
            ["Parking Attendant", "Cancel Reservation, Check-In, Check-Out", "Manual booth override or assisted checkout"],
            ["Payment Gateway", "Process Digital Payment", "UPI / Card / FASTag settlement at exit"],
            ["System Admin", "Manage Tariffs, Maintenance & Revenue Reports", "Administrative console governance"],
        ],
        [1.5, 2.8, 2.3],
    )

    add_heading_1(doc, "5.2 Sequence Diagram — End-to-End Check-In & Check-Out", page_break=True)
    add_body(
        doc,
        "The Sequence Diagram traces time-ordered interactions across five lifelines: driver, ui (WebDashboard), "
        "svc (SmartParkingService), db (ParkingDatabase), and pg (PaymentGateway). An alt combined fragment models "
        "the branching logic between pre-reserved arrivals (which claim their held bay) and walk-in arrivals (which "
        "query the lowest available matching slot). The lower phase illustrates exit billing, UPI/Card settlement, "
        "slot release back to AVAILABLE, and digital receipt display."
    )
    add_figure(doc, ARTIFACTS / "uml_sequence.png", "Figure 5.2: UML Sequence Diagram — Check-In Allocation (alt Fragment) and Exit Payment Settlement.", width_in=5.9)
    add_body(
        doc,
        "Key Architectural Takeaway: Notice that SmartParkingService acts as a transactional coordinator—it never "
        "exposes raw SQL queries to the UI layer, and it commits slot release and payment insertion together only "
        "after fee computation and payment authorization succeed."
    )

    add_heading_1(doc, "5.3 State Machine Diagram — Slot & Ticket Lifecycles", page_break=True)
    add_body(
        doc,
        "Because parking bays and tickets represent real-world physical resources, illegal state transitions (such as "
        "putting an occupied slot into maintenance or paying the same ticket twice) must be impossible. The State "
        "Machine Diagram formalizes two finite state machines enforced by SmartParkingService:"
    )
    add_figure(doc, ARTIFACTS / "uml_state_machine.png", "Figure 5.3: UML State Machine Diagram — (A) ParkingSlot and (B) ParkingTicket Valid Transitions & Guards.", width_in=5.9)
    add_styled_table(
        doc,
        ["Entity", "From State", "Event / Guard", "To State", "Enforcing Method"],
        [
            ["ParkingSlot", "AVAILABLE", "create_reservation() [matching slot]", "RESERVED", "SmartParkingService.create_reservation"],
            ["ParkingSlot", "RESERVED", "cancel_reservation() [CONFIRMED]", "AVAILABLE", "SmartParkingService.cancel_reservation"],
            ["ParkingSlot", "AVAILABLE / RESERVED", "check_in() [valid plate]", "OCCUPIED", "SmartParkingService.check_in"],
            ["ParkingSlot", "OCCUPIED", "check_out() [payment recorded]", "AVAILABLE", "SmartParkingService.check_out"],
            ["ParkingSlot", "AVAILABLE <-> MAINTENANCE", "set_maintenance(bool) [not OCCUPIED]", "MAINTENANCE / AVAILABLE", "SmartParkingService.set_slot_maintenance"],
            ["ParkingTicket", "ACTIVE", "check_out() [fee settled]", "PAID", "SmartParkingService.check_out"],
        ],
        [1.0, 1.35, 1.75, 1.15, 1.35],
    )

    add_heading_1(doc, "5.4 Activity Diagram — Automated Operational Workflow", page_break=True)
    add_body(
        doc,
        "The Activity Diagram captures the end-to-end control flow from vehicle arrival to exit receipt issuance. "
        "After checking reservation status and slot availability (routing to a Lot Full flow-final termination node if "
        "capacity is exhausted), a UML fork bar splits execution into parallel database updates—marking the slot "
        "OCCUPIED and creating an ACTIVE ParkingTicket—before a join bar synchronizes them. At exit, a decision diamond "
        "evaluates whether the calculated fee exceeds ₹0.00 (skipping payment inside the 15-minute grace window)."
    )
    add_figure(doc, ARTIFACTS / "uml_activity.png", "Figure 5.4: UML Activity Diagram — Entry Decision Gates, Fork/Join Concurrency, and INR Fee Settlement.", width_in=5.2)

    add_heading_1(doc, "5.5 Class Diagram — Domain Model & Service Layer", page_break=True)
    add_body(
        doc,
        "The Class Diagram maps directly 1:1 to the Python dataclasses and service facades implemented in src/models.py, "
        "src/database.py, and src/service.py. SmartParkingService holds a composition relationship with ParkingDatabase, "
        "applies TariffPolicy rules during fee calculation, manages ParkingSlot instances (0..*), issues ParkingTicket "
        "records (0..*), and books Reservation entries (0..*). Each settled ticket is linked to zero or one Payment."
    )
    add_figure(doc, ARTIFACTS / "uml_class.png", "Figure 5.5: UML Class Diagram — Implemented Domain Dataclasses, Enumerations, and Associations.", width_in=5.95)
    add_styled_table(
        doc,
        ["Class / Enum", "Module", "Design Role"],
        [
            ["SmartParkingService", "src/service.py", "Application facade encapsulating business rules, validation, and metrics aggregation."],
            ["ParkingDatabase", "src/database.py", "Repository/connection manager providing transactional context & schema initialization."],
            ["ParkingSlot, Vehicle, TariffPolicy", "src/models.py", "Core infrastructure & tariff domain dataclasses."],
            ["ParkingTicket, Reservation, Payment", "src/models.py", "Transactional lifecycle records persisted across check-in, booking, and checkout."],
            ["VehicleType, SlotStatus, TicketStatus, ReservationStatus", "src/models.py", "String-backed Python Enums ensuring strict type safety across JSON & SQLite."],
        ],
        [2.0, 1.3, 3.3],
    )

    # ------------------------------------------------------------------
    # SECTION 6: ARCHITECTURE, REST API & 1-2 PAGES OF SOURCE CODE
    # ------------------------------------------------------------------
    add_heading_1(doc, "6. System Implementation & Source Code", page_break=True)
    add_heading_2(doc, "6.1 Layered Software Architecture & REST API Contract")
    add_body(
        doc,
        "ParkIQ is structured using a four-tier layered architecture so presentation logic, HTTP transport, domain "
        "validation, and relational persistence remain cleanly decoupled. In addition, the web frontend automatically "
        "detects static hosting environments (such as GitHub Pages) and seamlessly switches to an identical client-side "
        "localStorage engine when no Python API server is present."
    )
    add_styled_table(
        doc,
        ["Module / File", "Architectural Layer", "Key Responsibilities"],
        [
            ["src/models.py", "Domain Model", "Enumerations and dataclasses representing slots, vehicles, tickets, reservations, tariffs, and payments."],
            ["src/database.py", "Persistence (SQLite)", "Schema DDL, foreign-key pragma enforcement, transactional commit/rollback context manager, demo seeding."],
            ["src/service.py", "Business Service", "Slot allocation, reservation priority claim, INR fee calculation, maintenance guards, KPI metrics."],
            ["src/server.py", "HTTP / REST API", "Multi-threaded HTTP server (ThreadingHTTPServer) exposing 6 REST endpoints + serving web/ static assets."],
            ["web/index.html, styles.css, app.js", "Presentation UI", "Responsive dashboard, live slot grid, tabbed check-in/reservation forms, and GitHub Pages fallback."],
            ["tests/test_parking.py", "Verification Suite", "12 automated unit and in-process HTTP integration tests (TC-01 through TC-12)."],
        ],
        [1.85, 1.35, 3.4],
    )

    add_heading_3(doc, "REST JSON API Endpoint Specification")
    add_styled_table(
        doc,
        ["Method & Endpoint", "Request Body (JSON)", "Success Response", "Error Handling"],
        [
            ["GET /api/dashboard", "None", "200 OK — metrics, slots, tickets, reservations, payments, tariffs", "500 if DB locked"],
            ["POST /api/checkin", "{plate_number, vehicle_type, owner_name, phone}", "201 Created — {ticket: ParkingTicket}", "400 on duplicate active plate or lot full"],
            ["POST /api/checkout", "{ticket_id, payment_method}", "200 OK — {receipt: {amount_paid, payment_id, ...}}", "400 if ticket missing or already PAID"],
            ["POST /api/reservations", "{plate_number, vehicle_type, owner_name, duration_hours}", "201 Created — {reservation: Reservation}", "400 if invalid duration or no slot free"],
            ["POST /api/reservations/cancel", "{reservation_id}", "200 OK — {status: 'cancelled'}", "400 if not CONFIRMED"],
            ["POST /api/slots/maintenance", "{slot_id, maintenance: bool}", "200 OK — {status: 'updated'}", "400 if slot OCCUPIED or RESERVED"],
        ],
        [1.65, 1.9, 1.65, 1.4],
    )

    # Core 1.5–2 pages of implementation code (models.py + core service.py)
    doc.add_page_break()
    models_snippet = (ROOT / "src" / "models.py").read_text(encoding="utf-8").strip()
    service_lines = (ROOT / "src" / "service.py").read_text(encoding="utf-8").splitlines()
    core_snippet = "\n".join(service_lines[:158])

    add_code_block(
        doc,
        "6.2 Core Source Code Implementation — src/models.py (Domain Models)",
        models_snippet,
        font_pt=7.4,
    )
    add_code_block(
        doc,
        "6.3 Core Source Code Implementation — src/service.py (Fee Engine, Check-In & Check-Out)",
        core_snippet,
        font_pt=7.4,
    )

    # ------------------------------------------------------------------
    # SECTION 7: IMPLEMENTATION SCREENSHOTS
    # ------------------------------------------------------------------
    add_heading_1(doc, "7. Implementation Screenshots & UI Walkthrough", page_break=True)
    add_body(
        doc,
        "The screenshots below were captured directly from the live running ParkIQ web application backed by SQLite3. "
        "They demonstrate real-time KPI updates, Indian Rupee (₹) tariff display, dynamic slot state transitions, and "
        "end-to-end check-in and check-out receipts."
    )

    add_heading_2(doc, "7.1 Live Parking Dashboard & Zone Telemetry")
    add_body(
        doc,
        "Upon launching the console, the top KPI bar summarizes 18 total bays across 3 zones / 2 floors (10 available, "
        "7 occupied or reserved at 38.9% utilization, ₹300.00 settled revenue, and 5 active tickets). Zone B highlights "
        "EV bays with lightning indicators (⚡) and bay B-106 isolated in MAINTENANCE status."
    )
    add_figure(
        doc,
        ARTIFACTS / "app_dashboard.png",
        "Figure 7.1: Live Parking Dashboard showing Zones A–C slot telemetry, KPI cards, and INR (₹) tariff schedule.",
        width_in=5.45,
    )

    add_heading_2(doc, "7.2 Automated Vehicle Check-In & Slot Allocation")
    add_body(
        doc,
        "Submitting the Vehicle Check-In form for Car DL-04-CA-9988 automatically selects the lowest available Car slot "
        "(A-102), transitions it from AVAILABLE (green) to OCCUPIED (red), increments active tickets to 6 (44.4% "
        "utilization), and displays a green confirmation banner with the generated Ticket ID."
    )
    add_figure(
        doc,
        ARTIFACTS / "app_checkin.png",
        "Figure 7.2: Automated Vehicle Check-In — Plate DL-04-CA-9988 allocated to bay A-102 with live state update.",
        width_in=5.45,
    )

    add_heading_2(doc, "7.3 Vehicle Check-Out Settlement & Advance Reservations")
    add_body(
        doc,
        "Clicking Check Out on active ticket TKT-1001 (DL-01-AB-4321 in bay A-101) computes the 3-hour Car tariff "
        "(₹120.00), records a UPI payment receipt, increases Today's Revenue from ₹300.00 to ₹420.00, and immediately "
        "releases bay A-101 back to AVAILABLE (green). The right panel also displays the Advance Reservation tab."
    )
    add_figure(
        doc,
        ARTIFACTS / "app_checkout_reserve.png",
        "Figure 7.3: Vehicle Check-Out & Advance Reservation view — Ticket TKT-1001 settled via UPI (₹120.00); revenue updated to ₹420.00.",
        width_in=5.45,
    )

    # ------------------------------------------------------------------
    # SECTION 8: TEST CASES & TEST RESULTS
    # ------------------------------------------------------------------
    add_heading_1(doc, "8. Test Cases & Verification Results", page_break=True)
    add_heading_2(doc, "8.1 Verification Methodology")
    add_body(
        doc,
        "Every core requirement and state-transition guard in ParkIQ is verified via an isolated automated test suite "
        "(tests/test_parking.py). Each test method provisions a fresh temporary SQLite database seeded with realistic "
        "demo records, exercises positive flows, boundary values (14-minute grace vs. 2h 10m ceiling vs. 12h daily cap), "
        "negative error guards, and an HTTP REST API roundtrip across /api/checkin and /api/dashboard."
    )

    add_heading_2(doc, "8.2 Formal Test Case Matrix (TC-01 to TC-12)")
    add_styled_table(
        doc,
        ["Test ID", "Scenario", "Input / Precondition", "Expected Output", "Status"],
        [
            ["TC-01", "Walk-in Slot Allocation", "Check in CAR DL-08-ZZ-1111", "Assigns lowest free CAR bay (A-102); slot -> OCCUPIED", "PASS"],
            ["TC-02", "Duplicate Plate Guard", "Check in already-parked DL-01-AB-4321", "Raises ParkingError; prevents duplicate active ticket", "PASS"],
            ["TC-03", "Full-Lot Rejection", "Check in 2nd SUV when only B-105 free", "1st succeeds (B-105); 2nd raises ParkingError", "PASS"],
            ["TC-04", "Grace Period Billing", "Calculate CAR fee for 14-minute stay", "Returns ₹0.00 (within 15-min grace period)", "PASS"],
            ["TC-05", "Ceiling Hour & Daily Cap", "Calculate CAR fee for 2h10m & 12h00m", "Returns ₹120.00 (3h) and ₹320.00 (daily cap)", "PASS"],
            ["TC-06", "Checkout & Slot Release", "Check out TKT-1002 via UPI", "Ticket -> PAID, payment saved, A-103 -> AVAILABLE", "PASS"],
            ["TC-07", "Double Checkout Guard", "Check out already-settled TKT-0998", "Raises ParkingError; prevents double billing", "PASS"],
            ["TC-08", "Reserved Arrival Check-In", "Reserve EV MH-02-EV-7777 then check in", "Claims pre-assigned bay B-102 cleanly", "PASS"],
            ["TC-09", "Cancel Reservation", "Cancel CONFIRMED reservation RES-501", "Reservation -> CANCELLED; bay A-104 -> AVAILABLE", "PASS"],
            ["TC-10", "Maintenance Guard", "Toggle maintenance on A-101 vs A-102", "Blocks occupied A-101; sets A-102 MAINTENANCE", "PASS"],
            ["TC-11", "Timestamp Validation", "Exit time 5 mins earlier than entry", "Raises ParkingError for invalid time order", "PASS"],
            ["TC-12", "HTTP REST API Roundtrip", "POST /api/checkin then GET /api/dashboard", "Returns HTTP 201 + 200 JSON with 6 active tickets", "PASS"],
        ],
        [0.65, 1.35, 1.95, 1.95, 0.6],
    )

    test_output = run_live_tests()
    add_code_block(
        doc,
        "8.3 Live Automated Test Execution Output (python -m unittest tests/test_parking.py -v)",
        test_output,
        font_pt=7.4,
    )

    # ------------------------------------------------------------------
    # SECTION 9 & 10: CONCLUSION, FUTURE SCOPE & REFERENCES
    # ------------------------------------------------------------------
    add_heading_1(doc, "9. Conclusion & Future Enhancements")
    add_heading_2(doc, "9.1 Project Summary & Engineering Outcomes")
    add_body(
        doc,
        "The Smart Parking Management System (ParkIQ) demonstrates how disciplined software engineering—progressing from "
        "problem framing and stakeholder alignment to formal SRS authoring, five-view UML 2.5 modeling, clean layered "
        "implementation, and automated verification—solves real-world urban parking inefficiencies. By encapsulating all "
        "slot allocation, reservation claiming, INR (₹) tariff billing, and state-machine guards inside SmartParkingService "
        "backed by atomic SQLite3 transactions, ParkIQ eliminates double allocations, prevents billing errors, and gives "
        "facility operators instant visibility over multi-floor bay utilization. All 12 unit and integration test cases "
        "pass reliably with zero external runtime dependencies, and the frontend is deployed publicly via GitHub Pages."
    )

    add_heading_2(doc, "9.2 Known Limitations & Future Roadmap")
    add_styled_table(
        doc,
        ["Phase / Area", "Current Limitation", "Planned Future Enhancement"],
        [
            ["IoT Bay Telemetry", "Slot occupancy changes via gate check-in/out actions only.", "Integrate ultrasonic/LiDAR bay sensors over MQTT to confirm physical vehicle presence."],
            ["Automated Gate Vision", "License plate strings are entered manually by attendants.", "Add OpenCV + ANPR OCR camera pipeline to auto-populate plate numbers at entry lanes."],
            ["EV Charger Billing", "EV bays charge flat hourly parking tariffs (₹60/hr).", "Integrate OCPP smart-charger telemetry to bill kWh energy consumed alongside parking duration."],
            ["Payments & FASTag", "Payment method (UPI/Card) is recorded on checkout confirmation.", "Integrate live Razorpay/UPI dynamic QR generation and NHAI FASTag toll-tag deduction."],
            ["Multi-Site Cloud Scale", "Single-node SQLite database suited for one facility.", "Migrate repository adapter to PostgreSQL with JWT role-based auth for multi-city chains."],
        ],
        [1.4, 2.3, 2.9],
    )

    add_heading_1(doc, "10. References")
    refs = [
        "[1] Object Management Group (OMG), \"OMG Unified Modeling Language (OMG UML), Version 2.5.1,\" Dec. 2017. [Online]. Available: https://www.omg.org/spec/UML/2.5.1",
        "[2] ISO/IEC/IEEE, \"ISO/IEC/IEEE 29148:2018 Systems and software engineering — Life cycle processes — Requirements engineering,\" IEEE Standards Association, 2018.",
        "[3] I. Sommerville, Software Engineering, 10th ed. Boston, MA, USA: Pearson, 2015.",
        "[4] R. S. Pressman and B. R. Maxim, Software Engineering: A Practitioner's Approach, 9th ed. New York, NY, USA: McGraw-Hill Education, 2020.",
        "[5] Python Software Foundation, \"Python 3.14 Standard Library Documentation (sqlite3, http.server, unittest, dataclasses),\" 2026. [Online]. Available: https://docs.python.org/3/",
        "[6] SQLite Consortium, \"SQLite Documentation — Atomic Commit, Transactions, and Foreign Key Support,\" 2026. [Online]. Available: https://www.sqlite.org/docs.html",
        "[7] T. Lin, H. Rivano, and F. Le Mouel, \"A Survey of Smart Parking Solutions,\" IEEE Transactions on Intelligent Transportation Systems, vol. 18, no. 12, pp. 3229–3253, Dec. 2017.",
        "[8] GitHub Docs, \"Publishing with a custom GitHub Actions workflow — GitHub Pages Documentation,\" 2026. [Online]. Available: https://docs.github.com/en/pages",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4.5)
        p.paragraph_format.left_indent = Inches(0.28)
        p.paragraph_format.first_line_indent = Inches(-0.28)
        p.paragraph_format.line_spacing = 1.15
        if "https://" in ref:
            prefix, url = ref.split("https://", 1)
            full_url = "https://" + url
            r = p.add_run(prefix)
            r.font.name = "Calibri"
            r.font.size = Pt(9.8)
            r.font.color.rgb = SLATE
            add_hyperlink(p, full_url, full_url, font_size_pt=9.8)
        else:
            r = p.add_run(ref)
            r.font.name = "Calibri"
            r.font.size = Pt(9.8)
            r.font.color.rgb = SLATE

    try:
        doc.save(OUT_DOCX)
        print(f"Saved Word document: {OUT_DOCX}")
    except PermissionError:
        doc.save(FALLBACK_DOCX)
        print(f"Target was locked by Word; saved Word document to: {FALLBACK_DOCX}")


if __name__ == "__main__":
    main()
