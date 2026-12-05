"""
Generate docs/MT2026045_Project_Report.pdf (submission report).
Source narrative: PROJECT_REPORT.md
Run:  python docs/generate_project_report_pdf.py
"""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Flowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

OUT = Path(__file__).with_name("MT2026045_Project_Report.pdf")
GITHUB = "https://github.com/Krishnabh-Das/ESD_mini_project"

INK = colors.HexColor("#152033")
MUTED = colors.HexColor("#5a687a")
ACCENT = colors.HexColor("#1a5f7a")
SOFT = colors.HexColor("#e8f1f5")
LINE = colors.HexColor("#cdd7e3")
WHITE = colors.white
CARD = colors.HexColor("#f7fafc")


class BoxFlow(Flowable):
    def __init__(self, labels, width, height=26 * mm):
        super().__init__()
        self.labels = labels
        self.width = width
        self.height = height

    def draw(self):
        c = self.canv
        n = len(self.labels)
        gap = 8
        bw = (self.width - gap * (n - 1)) / n
        bh = 14 * mm
        y = (self.height - bh) / 2
        for i, label in enumerate(self.labels):
            x = i * (bw + gap)
            c.setFillColor(SOFT)
            c.setStrokeColor(ACCENT)
            c.setLineWidth(1.1)
            c.roundRect(x, y, bw, bh, 5, fill=1, stroke=1)
            c.setFillColor(INK)
            c.setFont("Helvetica-Bold", 7.5)
            for j, line in enumerate(label.split("\n")):
                c.drawCentredString(x + bw / 2, y + bh - 5.2 * mm - j * 9, line)
            if i < n - 1:
                mid = y + bh / 2
                c.setStrokeColor(ACCENT)
                c.line(x + bw + 1, mid, x + bw + gap - 1, mid)
                c.line(x + bw + gap - 5, mid + 3, x + bw + gap - 1, mid)
                c.line(x + bw + gap - 5, mid - 3, x + bw + gap - 1, mid)


class ErDiagram(Flowable):
    def __init__(self, width, height=52 * mm):
        super().__init__()
        self.width = width
        self.height = height

    def draw(self):
        c = self.canv
        boxes = [
            (5, 34, "Employee"),
            (55, 34, "FacultyCourse"),
            (110, 34, "Course"),
            (110, 8, "CourseSchedule"),
            (160, 34, "Specialisation"),
            (5, 8, "Student"),
            (55, 8, "StudentCourse"),
            (160, 8, "AppUser"),
        ]
        # scale to width
        scale = self.width / 210.0
        c.setStrokeColor(ACCENT)
        c.setLineWidth(1)
        # lines
        links = [
            ((5 + 22), (34 + 5), (55), (34 + 5)),
            ((55 + 28), (34 + 5), (110), (34 + 5)),
            ((110 + 22), (34), (110 + 22), (8 + 10)),
            ((110 + 40), (34 + 5), (160), (34 + 5)),
            ((5 + 22), (8 + 10), (55), (8 + 5)),
            ((55 + 28), (8 + 5), (110), (8 + 5)),
            ((5 + 10), (34), (160 + 10), (8 + 10)),
        ]
        for x1, y1, x2, y2 in links:
            c.line(x1 * scale, y1 * mm * (self.height / (52 * mm)), x2 * scale, y2 * mm * (self.height / (52 * mm)))

        for x, y, label in boxes:
            bx, by = x * scale, y * mm * (self.height / (52 * mm))
            bw, bh = 40 * scale, 10 * mm
            c.setFillColor(SOFT)
            c.roundRect(bx, by, bw, bh, 4, fill=1, stroke=1)
            c.setFillColor(INK)
            c.setFont("Helvetica-Bold", 7)
            c.drawCentredString(bx + bw / 2, by + 3.5 * mm, label)


def styles():
    base = getSampleStyleSheet()
    return {
        "cover_title": ParagraphStyle(
            "CT", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=22, textColor=INK, leading=26, spaceAfter=8, alignment=1,
        ),
        "cover_sub": ParagraphStyle(
            "CS", parent=base["Normal"], fontName="Helvetica",
            fontSize=11, textColor=MUTED, leading=15, alignment=1, spaceAfter=4,
        ),
        "h": ParagraphStyle(
            "H", parent=base["Heading1"], fontName="Helvetica-Bold",
            fontSize=13, textColor=ACCENT, spaceBefore=10, spaceAfter=6,
        ),
        "h2": ParagraphStyle(
            "H2", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=11, textColor=INK, spaceBefore=8, spaceAfter=4,
        ),
        "p": ParagraphStyle(
            "P", parent=base["Normal"], fontName="Helvetica",
            fontSize=9.5, textColor=INK, leading=13, spaceAfter=5,
        ),
        "cap": ParagraphStyle(
            "Cap", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=8, textColor=MUTED, spaceBefore=2, spaceAfter=8,
        ),
        "small": ParagraphStyle(
            "Sm", parent=base["Normal"], fontName="Helvetica",
            fontSize=8.5, textColor=INK, leading=11,
        ),
        "link": ParagraphStyle(
            "Lk", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=10, textColor=ACCENT, alignment=1, spaceBefore=6, spaceAfter=6,
        ),
    }


def banner(text, width):
    t = Table([[text]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ACCENT),
        ("TEXTCOLOR", (0, 0), (-1, -1), WHITE),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def pretty_table(headers, rows, widths):
    data = [headers] + rows
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), SOFT),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("TEXTCOLOR", (0, 0), (-1, -1), INK),
        ("GRID", (0, 0), (-1, -1), 0.4, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def meta_card(width):
    rows = [
        ["Student", "Krishnabh Das"],
        ["Roll No.", "MT2026045"],
        ["Course", "CSE513B Enterprise Software Development"],
        ["Use Case", "3.4 Faculty Display Timetable"],
        ["GitHub", GITHUB],
        ["Stack", "Spring Boot 3.3 · React (Vite) · H2 · Google OAuth"],
    ]
    t = Table(rows, colWidths=[32 * mm, width - 32 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), SOFT),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TEXTCOLOR", (0, 0), (-1, -1), INK),
        ("GRID", (0, 0), (-1, -1), 0.5, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def build():
    s = styles()
    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
        title="MT2026045 Project Report — Use Case 3.4",
        author="Krishnabh Das",
    )
    w = A4[0] - 32 * mm
    story = []

    # Cover
    story.append(Spacer(1, 28 * mm))
    story.append(Paragraph("IIIT Bangalore", s["cover_sub"]))
    story.append(Paragraph("CSE513B · Enterprise Software Development", s["cover_sub"]))
    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph("Mini Project Report", s["cover_title"]))
    story.append(Paragraph("Academic ERP — Faculty Display Timetable", s["cover_sub"]))
    story.append(Paragraph("Use Case 3.4", s["cover_sub"]))
    story.append(Spacer(1, 10 * mm))
    story.append(meta_card(w))
    story.append(Paragraph(f'<link href="{GITHUB}">{GITHUB}</link>', s["link"]))
    story.append(Paragraph(
        "Submit this report with the GitHub link. Software and SQL scripts are in the repository.",
        s["cap"],
    ))

    story.append(PageBreak())

    # 1 Problem
    story.append(banner("1 · Problem statement", w))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "Faculty logs in and views the timetable for all courses they teach "
        "(specialization + room). Selecting a course shows enrolled students.",
        s["p"],
    ))
    story.append(Paragraph(
        "Also required: Google OAuth with Admin and Normal User roles, validation / "
        "exception handling, and database design for the relevant Academic ERP subset.",
        s["p"],
    ))

    # 2 Software / GitHub
    story.append(banner("2 · Deliverable #1 — Software (GitHub)", w))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(f"<b>Repository:</b> {GITHUB}", s["p"]))
    story.append(BoxFlow(["React Vite\nUI :5173", "Spring Boot\nAPI + OIDC", "H2 DB\nJPA entities"], w))
    story.append(Paragraph("Session cookie via Vite proxy; Google OIDC maps email → ADMIN / USER.", s["cap"]))
    story.append(pretty_table(
        ["Role", "Who", "Can do"],
        [
            ["ADMIN", "ADMIN_EMAILS Google account", "Any faculty timetable + roster"],
            ["USER", "Faculty Google = employees.email", "Own timetable + own course students"],
        ],
        [28 * mm, 55 * mm, w - 83 * mm],
    ))
    story.append(Spacer(1, 3 * mm))
    story.append(pretty_table(
        ["API", "Access"],
        [
            ["GET /api/auth/me", "Logged-in session"],
            ["GET /api/faculty/me/timetable", "Faculty USER"],
            ["GET /api/faculty/{id}/timetable", "ADMIN or self"],
            ["GET /api/faculty", "ADMIN"],
            ["GET /api/courses/{id}/students", "ADMIN or teaching faculty"],
        ],
        [70 * mm, w - 70 * mm],
    ))

    story.append(PageBreak())

    # 3 DB Design
    story.append(banner("3 · Deliverable #2 — Database Design", w))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("3.1 Conceptual design (relevant classes only)", s["h2"]))
    story.append(ErDiagram(w))
    story.append(Paragraph(
        "Employee–Course via FacultyCourse; Course–Schedule; Course–Specialisation; "
        "Student–Course; AppUser links Google identity to Employee.",
        s["cap"],
    ))

    story.append(Paragraph("3.2 Logical design (OR mapping)", s["h2"]))
    story.append(pretty_table(
        ["Class", "Table", "Key mapping"],
        [
            ["Employee", "employees", "PK employee_id · email UNIQUE · FK department"],
            ["Course", "courses", "PK course_id · course_code UNIQUE"],
            ["FacultyCourse", "faculty_courses", "FK faculty_id, course_id · UNIQUE pair"],
            ["CourseSchedule", "course_schedule", "FK course_id · day_of_week · time_slot · room"],
            ["Specialisation", "specialisation", "PK · code UNIQUE"],
            ["SpecialisationCourse", "specialisation_course", "FK specialisation + course"],
            ["Student", "students", "PK · roll_number UNIQUE"],
            ["StudentCourse", "student_courses", "FK student + course"],
            ["AppUser", "app_users", "email · role · FK employee_id"],
        ],
        [38 * mm, 42 * mm, w - 80 * mm],
    ))
    story.append(Paragraph(
        "Reserved words avoided: day_of_week, time_slot, academic_year (H2-safe).",
        s["cap"],
    ))

    story.append(Paragraph("3.3 Implementation scripts (class style)", s["h2"]))
    story.append(pretty_table(
        ["Script", "Purpose"],
        [
            ["database/create_academic_erp.sql", "CREATE TABLE + PK / FK / UNIQUE"],
            ["database/alter_academic_erp.sql", "Indexes for faculty/course/roster queries"],
            ["database/insert_academic_erp.sql", "Demo faculty, schedules, enrollments"],
        ],
        [58 * mm, w - 58 * mm],
    ))
    story.append(Paragraph(
        "Local runtime: H2 file DB + JPA ddl-auto=update + SeedData (same content as insert).",
        s["p"],
    ))

    story.append(PageBreak())

    # 4 Backend / Frontend viva
    story.append(banner("4 · Spring Boot structure (viva)", w))
    story.append(Spacer(1, 3 * mm))
    story.append(BoxFlow(["Controller", "Service", "Repository", "Entity/DTO"], w))
    story.append(Paragraph(
        "Package edu.iiitb.esd.academicerp · ApiExceptionHandler returns ApiError · "
        "CustomOidcUserService assigns roles · FacultyTimetableService builds slots + roster.",
        s["p"],
    ))
    story.append(pretty_table(
        ["Exception demo", "Status"],
        [
            ["Not logged in", "401"],
            ["Faculty views another faculty timetable", "403"],
            ["Unknown course / faculty", "404"],
            ["No courses assigned", "200 empty slots"],
        ],
        [90 * mm, w - 90 * mm],
    ))
    story.append(Paragraph(
        "<b>Change later:</b> field → entity+DTO+service · endpoint → controller+service · "
        "rule → service/exception · auth → SecurityConfig / @PreAuthorize",
        s["p"],
    ))

    story.append(Spacer(1, 4 * mm))
    story.append(banner("5 · React structure (viva)", w))
    story.append(Spacer(1, 3 * mm))
    story.append(BoxFlow(["LoginPage", "AuthContext", "TimetablePage", "StudentTable"], w))
    story.append(Paragraph(
        "USER: /api/faculty/me/timetable → click → /api/courses/{id}/students. "
        "ADMIN: /api/faculty picker then same timetable UI.",
        s["p"],
    ))
    story.append(Paragraph(
        "<b>Change later:</b> api/client.js · pages/ + App route · TimetableGrid · AuthContext.",
        s["p"],
    ))

    story.append(Spacer(1, 4 * mm))
    story.append(banner("6 · Demo checklist (Deliverable #3)", w))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "1) Admin Google login → pick faculty → specialization + room on cells → open roster<br/>"
        "2) Faculty Google login → only own timetable<br/>"
        "3) Show 401 / 403 exception paths<br/>"
        "4) Explain change points above",
        s["p"],
    ))
    story.append(Paragraph(
        "Run: backend/run-local.ps1 · frontend npm run dev · "
        "GCP redirect http://localhost:5173/login/oauth2/code/google",
        s["cap"],
    ))
    story.append(Paragraph(f"GitHub (submit with this PDF): {GITHUB}", s["p"]))

    doc.build(story)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build()
