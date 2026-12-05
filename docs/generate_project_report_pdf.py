"""
Generate docs/MT2026045_Project_Report.pdf — full academic mini-project report.
Source narrative: PROJECT_REPORT.md
Run: python docs/generate_project_report_pdf.py
"""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Flowable,
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    Preformatted,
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
SOFT = colors.HexColor("#e4eef3")
HEADER_BG = colors.HexColor("#1a5f7a")
LINE = colors.HexColor("#b8c7d4")
PK = colors.HexColor("#0d3d4d")
WHITE = colors.white
ROW_ALT = colors.HexColor("#f5f8fa")


# ---------- custom drawings ----------

class EntityBox(Flowable):
    """ER-style table box: title + attribute lines (PK/FK)."""

    def __init__(self, title, attrs, width):
        super().__init__()
        self.title = title
        self.attrs = attrs
        self.box_width = width
        self.header_h = 7.2 * mm
        self.row_h = 4.2 * mm
        self.height = self.header_h + len(attrs) * self.row_h + 1.5 * mm
        self.width = width

    def draw(self):
        c = self.canv
        w, h = self.box_width, self.height
        c.setStrokeColor(ACCENT)
        c.setLineWidth(1)
        c.setFillColor(WHITE)
        c.rect(0, 0, w, h, fill=1, stroke=1)
        c.setFillColor(HEADER_BG)
        c.rect(0, h - self.header_h, w, self.header_h, fill=1, stroke=1)
        c.setFillColor(WHITE)
        c.setFont("Helvetica-Bold", 8)
        c.drawCentredString(w / 2, h - self.header_h + 2.2 * mm, self.title)
        c.setFillColor(INK)
        y = h - self.header_h - self.row_h + 1.2 * mm
        for attr in self.attrs:
            if attr.startswith("PK "):
                c.setFont("Helvetica-Bold", 6.5)
                c.setFillColor(PK)
            elif attr.startswith("FK "):
                c.setFont("Helvetica-Oblique", 6.5)
                c.setFillColor(ACCENT)
            else:
                c.setFont("Helvetica", 6.5)
                c.setFillColor(INK)
            c.drawString(2.2 * mm, y, attr)
            y -= self.row_h


class SchemaPage(Flowable):
    """Two-column layout of entity boxes + relationship captions."""

    def __init__(self, entities, width, height=None):
        super().__init__()
        self.entities = entities  # list of (title, attrs)
        self.width = width
        col_w = (width - 8 * mm) / 2
        self.boxes = [EntityBox(t, a, col_w) for t, a in entities]
        # pack into two columns
        left_h = right_h = 0
        gap = 3 * mm
        self.placements = []  # (box, x, y_from_top)
        for i, box in enumerate(self.boxes):
            if i % 2 == 0:
                self.placements.append((box, 0, left_h))
                left_h += box.height + gap
            else:
                self.placements.append((box, col_w + 8 * mm, right_h))
                right_h += box.height + gap
        self.height = max(left_h, right_h) + 2 * mm

    def draw(self):
        for box, x, y_top in self.placements:
            box.canv = self.canv
            self.canv.saveState()
            self.canv.translate(x, self.height - y_top - box.height)
            box.draw()
            self.canv.restoreState()


class ArrowBoxes(Flowable):
    def __init__(self, labels, width, height=24 * mm):
        super().__init__()
        self.labels = labels
        self.width = width
        self.height = height

    def draw(self):
        c = self.canv
        n = len(self.labels)
        gap = 7
        bw = (self.width - gap * (n - 1)) / n
        bh = 13 * mm
        y = (self.height - bh) / 2
        for i, label in enumerate(self.labels):
            x = i * (bw + gap)
            c.setFillColor(SOFT)
            c.setStrokeColor(ACCENT)
            c.roundRect(x, y, bw, bh, 4, fill=1, stroke=1)
            c.setFillColor(INK)
            c.setFont("Helvetica-Bold", 7)
            lines = label.split("\n")
            ty = y + bh / 2 + 3.5 * (len(lines) - 1)
            for line in lines:
                c.drawCentredString(x + bw / 2, ty, line)
                ty -= 9
            if i < n - 1:
                mid = y + bh / 2
                c.setStrokeColor(ACCENT)
                c.setLineWidth(1.2)
                c.line(x + bw + 1, mid, x + bw + gap - 1, mid)
                c.line(x + bw + gap - 4, mid + 3, x + bw + gap - 1, mid)
                c.line(x + bw + gap - 4, mid - 3, x + bw + gap - 1, mid)


class RelLegend(Flowable):
    def __init__(self, width, height=28 * mm):
        super().__init__()
        self.width = width
        self.height = height

    def draw(self):
        c = self.canv
        c.setStrokeColor(LINE)
        c.setFillColor(ROW_ALT)
        c.roundRect(0, 0, self.width, self.height, 4, fill=1, stroke=1)
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(3 * mm, self.height - 5 * mm, "Relationships (cardinality)")
        c.setFont("Helvetica", 7)
        lines = [
            "Department (1) ——< (N) Employee",
            "Employee (M) ——< FacultyCourse >—— (N) Course",
            "Course (1) ——< (N) CourseSchedule     Course (M) ——< SpecialisationCourse >—— (N) Specialisation",
            "Student (M) ——< StudentCourse >—— (N) Course     AppUser (0..1) —— (0..1) Employee",
        ]
        y = self.height - 10 * mm
        for line in lines:
            c.drawString(3 * mm, y, line)
            y -= 4.2 * mm


# ---------- styles / helpers ----------

def styles():
    base = getSampleStyleSheet()
    return {
        "cover_kicker": ParagraphStyle(
            "ck", parent=base["Normal"], fontName="Helvetica",
            fontSize=10, textColor=MUTED, alignment=TA_CENTER, spaceAfter=3,
        ),
        "cover_title": ParagraphStyle(
            "ct", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=20, textColor=INK, alignment=TA_CENTER, leading=24, spaceAfter=6,
        ),
        "cover_sub": ParagraphStyle(
            "cs", parent=base["Normal"], fontName="Helvetica",
            fontSize=11, textColor=ACCENT, alignment=TA_CENTER, spaceAfter=4,
        ),
        "h1": ParagraphStyle(
            "h1", parent=base["Heading1"], fontName="Helvetica-Bold",
            fontSize=13, textColor=ACCENT, spaceBefore=4, spaceAfter=6,
        ),
        "h2": ParagraphStyle(
            "h2", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=10.5, textColor=INK, spaceBefore=7, spaceAfter=3,
        ),
        "p": ParagraphStyle(
            "p", parent=base["Normal"], fontName="Helvetica",
            fontSize=9, textColor=INK, leading=12.5, alignment=TA_JUSTIFY, spaceAfter=4,
        ),
        "bullet": ParagraphStyle(
            "b", parent=base["Normal"], fontName="Helvetica",
            fontSize=9, textColor=INK, leading=12, leftIndent=8, spaceAfter=2,
        ),
        "cap": ParagraphStyle(
            "cap", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=8, textColor=MUTED, spaceBefore=2, spaceAfter=6, alignment=TA_CENTER,
        ),
        "code": ParagraphStyle(
            "code", parent=base["Code"], fontName="Courier",
            fontSize=7, textColor=INK, leading=9, backColor=ROW_ALT,
            leftIndent=4, rightIndent=4, spaceBefore=2, spaceAfter=6,
        ),
        "toc": ParagraphStyle(
            "toc", parent=base["Normal"], fontName="Helvetica",
            fontSize=10, textColor=INK, leading=16, leftIndent=6,
        ),
        "api_title": ParagraphStyle(
            "api", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=9, textColor=ACCENT, spaceBefore=5, spaceAfter=2,
        ),
    }


def banner(text, width):
    t = Table([[text]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), HEADER_BG),
        ("TEXTCOLOR", (0, 0), (-1, -1), WHITE),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 11),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def pretty_table(headers, rows, widths, s):
    # wrap cells as Paragraphs for long text
    head = [Paragraph(f"<b>{h}</b>", s["bullet"]) for h in headers]
    body = []
    for row in rows:
        body.append([Paragraph(str(c), s["bullet"]) for c in row])
    data = [head] + body
    t = Table(data, colWidths=widths, repeatRows=1)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), SOFT),
        ("GRID", (0, 0), (-1, -1), 0.4, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style_cmds.append(("BACKGROUND", (0, i), (-1, i), ROW_ALT))
    t.setStyle(TableStyle(style_cmds))
    return t


def meta_table(width):
    rows = [
        ["Student", "Krishnabh Das"],
        ["Roll number", "MT2026045"],
        ["Programme / course", "CSE513B Enterprise Software Development, IIIT Bangalore"],
        ["Use case", "3.4 Faculty Display Timetable"],
        ["GitHub repository", GITHUB],
        ["Stack", "Spring Boot 3.3, Java 17, React (Vite), H2, Google OAuth/OIDC, RBAC"],
    ]
    t = Table(rows, colWidths=[38 * mm, width - 38 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), SOFT),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TEXTCOLOR", (0, 0), (-1, -1), INK),
        ("GRID", (0, 0), (-1, -1), 0.5, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    return t


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.line(16 * mm, 12 * mm, A4[0] - 16 * mm, 12 * mm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(16 * mm, 7 * mm, "MT2026045 · Use Case 3.4 · Academic ERP")
    canvas.drawRightString(A4[0] - 16 * mm, 7 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build():
    s = styles()
    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=14 * mm,
        bottomMargin=16 * mm,
        title="MT2026045 Project Report — Faculty Display Timetable",
        author="Krishnabh Das",
    )
    w = A4[0] - 32 * mm
    story = []

    # ===== COVER =====
    story.append(Spacer(1, 18 * mm))
    story.append(Paragraph("International Institute of Information Technology Bangalore", s["cover_kicker"]))
    story.append(Paragraph("CSE513B — Enterprise Software Development", s["cover_kicker"]))
    story.append(Spacer(1, 10 * mm))
    story.append(Paragraph("Mini Project Report", s["cover_title"]))
    story.append(Paragraph("Academic ERP: Faculty Display Timetable", s["cover_sub"]))
    story.append(Paragraph("Use Case 3.4", s["cover_sub"]))
    story.append(Spacer(1, 10 * mm))
    story.append(meta_table(w))
    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph(
        f"<b>Submit this PDF together with the GitHub link:</b><br/>{GITHUB}",
        ParagraphStyle("subnote", parent=s["p"], alignment=TA_CENTER),
    ))
    story.append(Paragraph(
        "Deliverable #1 (software) is in the repository. This report covers architecture, "
        "Deliverable #2 database design (schema + OR mapping + SQL), APIs, and viva notes.",
        s["cap"],
    ))

    story.append(PageBreak())

    # ===== TOC =====
    story.append(banner("Contents", w))
    story.append(Spacer(1, 4 * mm))
    for line in [
        "1. Introduction",
        "2. Objectives and scope",
        "3. System architecture",
        "4. Database design (Deliverable #2)",
        "5. API design",
        "6. Backend design",
        "7. Frontend design",
        "8. Authentication and RBAC",
        "9. Exception handling",
        "10. Testing and demonstration",
        "11. Conclusion and references",
    ]:
        story.append(Paragraph(line, s["toc"]))

    story.append(PageBreak())

    # ===== 1 INTRO =====
    story.append(banner("1. Introduction", w))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "This mini project implements <b>Use Case 3.4 — Faculty Display Timetable</b> from the "
        "Academic ERP problem statement for CSE513B Enterprise Software Development.",
        s["p"],
    ))
    story.append(Paragraph("1.1 Problem statement", s["h2"]))
    story.append(Paragraph(
        "Ask the faculty to login and then display his timetable for all the courses "
        "(including specialization and room number) he teaches. If a faculty selects a "
        "particular course, then display all the students enrolled for that course.",
        s["p"],
    ))
    story.append(Paragraph("1.2 Deliverables mapping", s["h2"]))
    story.append(pretty_table(
        ["Deliverable", "Coverage in this work"],
        [
            ["#1 Software (40%)", "React + Spring Boot + Google OAuth RBAC (GitHub repo)"],
            ["#2 Database design (20%)", "ER schema, OR mapping, create/alter/insert SQL"],
            ["#3 Demo / viva (40%)", "Normal + exception flows; Admin vs Faculty; change points"],
        ],
        [42 * mm, w - 42 * mm],
        s,
    ))

    # ===== 2 OBJECTIVES =====
    story.append(Spacer(1, 3 * mm))
    story.append(banner("2. Objectives and scope", w))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("2.1 Objectives", s["h2"]))
    for t in [
        "Faculty (Normal User) signs in with Google and views own teaching timetable.",
        "Each slot shows day, time, room, building, course, and specialization.",
        "Selecting a course lists enrolled students.",
        "Admin can pick any faculty and view the same information (RBAC).",
        "Expected errors return proper HTTP codes (not unhandled 500).",
    ]:
        story.append(Paragraph(f"• {t}", s["bullet"]))
    story.append(Paragraph("2.2 In scope / out of scope", s["h2"]))
    story.append(Paragraph(
        "<b>In scope:</b> ERD subset for 3.4, Google OIDC Admin/User roles, H2 local demo, SQL scripts.<br/>"
        "<b>Out of scope:</b> Course CRUD, grading, fees, hostel, placement, production MySQL hosting.",
        s["p"],
    ))

    story.append(PageBreak())

    # ===== 3 ARCH =====
    story.append(banner("3. System architecture", w))
    story.append(Spacer(1, 3 * mm))
    story.append(ArrowBoxes(
        ["Browser\nReact :5173", "Spring Boot\nAPI + OIDC", "H2 Database\nJPA entities"],
        w,
    ))
    story.append(Paragraph("Figure 1. Logical deployment and request path (Vite proxies /api and OAuth).", s["cap"]))
    story.append(Paragraph(
        "The React app talks to Spring Boot through the Vite development proxy so the browser "
        "origin stays on port 5173 (required for the Google OAuth redirect URI). Spring Security "
        "stores an HTTP session; the frontend sends cookies with credentials: include.",
        s["p"],
    ))
    story.append(Paragraph("3.1 End-to-end user flow", s["h2"]))
    story.append(ArrowBoxes(
        ["Login\nGoogle", "Session\n/api/auth/me", "Timetable\nslots API", "Course click\nstudents API"],
        w,
    ))
    story.append(Paragraph("Figure 2. Happy-path navigation after OAuth success.", s["cap"]))
    story.append(Paragraph("3.2 Repository structure", s["h2"]))
    story.append(Preformatted(
        "ESD_mini_project/\n"
        "  backend/     Spring Boot (edu.iiitb.esd.academicerp)\n"
        "  frontend/    React + Vite\n"
        "  database/    create_academic_erp.sql, alter_…, insert_…\n"
        "  docs/        Project report (this document)",
        s["code"],
    ))

    story.append(PageBreak())

    # ===== 4 DATABASE =====
    story.append(banner("4. Database design (Deliverable #2)", w))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "Design follows the Academic ERP ERD but includes <b>only</b> classes needed for "
        "faculty timetable and enrolled-student listing, plus AppUser for OAuth RBAC.",
        s["p"],
    ))
    story.append(Paragraph("4.1 Conceptual design — entities and attributes", s["h2"]))

    entities_page1 = [
        ("departments", [
            "PK department_id",
            "   name",
            "   capacity",
        ]),
        ("employees", [
            "PK employee_id",
            "   first_name, last_name",
            "   email (UNIQUE)",
            "   title, photograph_path",
            "FK department_id → departments",
        ]),
        ("courses", [
            "PK course_id",
            "   course_code (UNIQUE)",
            "   name, description",
            "   academic_year, term",
            "   credits, capacity",
        ]),
        ("faculty_courses", [
            "PK id",
            "FK faculty_id → employees",
            "FK course_id → courses",
            "   UNIQUE(faculty_id, course_id)",
        ]),
        ("course_schedule", [
            "PK id",
            "FK course_id → courses",
            "   time_slot",
            "   day_of_week",
            "   room, building",
        ]),
        ("specialisation", [
            "PK specialisation_id",
            "   code (UNIQUE), name",
            "   description",
            "   academic_year",
            "   credits_required",
        ]),
    ]
    story.append(SchemaPage(entities_page1, w))
    story.append(Paragraph("Figure 3a. Schema diagram (part 1) — PK bold, FK italic.", s["cap"]))

    story.append(PageBreak())
    story.append(banner("4. Database design (continued)", w))
    story.append(Spacer(1, 3 * mm))

    entities_page2 = [
        ("specialisation_course", [
            "PK id",
            "FK specialisation_id → specialisation",
            "FK course_id → courses",
            "   UNIQUE(specialisation_id, course_id)",
        ]),
        ("students", [
            "PK student_id",
            "   roll_number (UNIQUE)",
            "   first_name, last_name",
            "   email (UNIQUE)",
            "   photograph_path",
            "   cgpa, total_credits",
            "   graduation_year",
        ]),
        ("student_courses", [
            "PK id",
            "FK student_id → students",
            "FK course_id → courses",
            "   comments",
            "   UNIQUE(student_id, course_id)",
        ]),
        ("app_users", [
            "PK id",
            "   email (UNIQUE)",
            "   role (ADMIN | USER)",
            "   display_name",
            "FK employee_id → employees (nullable)",
        ]),
    ]
    story.append(SchemaPage(entities_page2, w))
    story.append(Paragraph("Figure 3b. Schema diagram (part 2).", s["cap"]))
    story.append(RelLegend(w))
    story.append(Paragraph("Figure 4. Relationship cardinality summary.", s["cap"]))

    story.append(Paragraph("4.2 Logical design — OR mapping", s["h2"]))
    story.append(pretty_table(
        ["Class", "Table", "Constraints / notes"],
        [
            ["Department", "departments", "PK department_id"],
            ["Employee", "employees", "email UNIQUE; FK department_id"],
            ["Course", "courses", "course_code UNIQUE"],
            ["FacultyCourse", "faculty_courses", "UNIQUE(faculty_id, course_id)"],
            ["CourseSchedule", "course_schedule", "day_of_week, time_slot (H2-safe names)"],
            ["Specialisation", "specialisation", "code UNIQUE"],
            ["SpecialisationCourse", "specialisation_course", "M:N link table"],
            ["Student", "students", "roll_number UNIQUE"],
            ["StudentCourse", "student_courses", "enrollment M:N"],
            ["AppUser", "app_users", "OAuth identity; role; optional employee FK"],
        ],
        [35 * mm, 42 * mm, w - 77 * mm],
        s,
    ))

    story.append(Paragraph("4.3 Implementation design — SQL scripts", s["h2"]))
    story.append(pretty_table(
        ["Script", "Purpose"],
        [
            ["database/create_academic_erp.sql", "CREATE TABLE with PK, FK, UNIQUE"],
            ["database/alter_academic_erp.sql", "Indexes for faculty/course/email lookups"],
            ["database/insert_academic_erp.sql", "Seed faculty, schedules, enrollments"],
        ],
        [55 * mm, w - 55 * mm],
        s,
    ))
    story.append(Paragraph("Excerpt — course_schedule:", s["bullet"]))
    story.append(Preformatted(
        "CREATE TABLE course_schedule (\n"
        "  id BIGINT AUTO_INCREMENT PRIMARY KEY,\n"
        "  course_id BIGINT NOT NULL,\n"
        "  time_slot VARCHAR(20) NOT NULL,\n"
        "  day_of_week VARCHAR(20) NOT NULL,\n"
        "  room VARCHAR(30), building VARCHAR(50),\n"
        "  FOREIGN KEY (course_id) REFERENCES courses(course_id)\n"
        ");",
        s["code"],
    ))
    story.append(Paragraph(
        "Local runtime uses H2 with JPA ddl-auto=update and SeedData mirroring the insert script.",
        s["p"],
    ))

    story.append(PageBreak())

    # ===== 5 APIs =====
    story.append(banner("5. API design", w))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "All JSON APIs are under <b>/api</b>. Unauthenticated access returns HTTP 401. "
        "The Vite app proxies these paths to Spring Boot on port 8080.",
        s["p"],
    ))
    story.append(Paragraph("5.1 Catalogue", s["h2"]))
    story.append(pretty_table(
        ["Method", "Path", "Roles", "Purpose"],
        [
            ["GET", "/api/auth/me", "ADMIN, USER", "Current user + role"],
            ["GET", "/api/faculty", "ADMIN", "Faculty list for picker"],
            ["GET", "/api/faculty/me/timetable", "USER", "Own timetable slots"],
            ["GET", "/api/faculty/{id}/timetable", "ADMIN or self", "Faculty timetable"],
            ["GET", "/api/courses/{id}/students", "ADMIN or teacher", "Enrolled students"],
        ],
        [18 * mm, 55 * mm, 32 * mm, w - 105 * mm],
        s,
    ))

    story.append(Paragraph("5.2 Sample responses", s["h2"]))
    story.append(Paragraph("GET /api/auth/me", s["api_title"]))
    story.append(Preformatted(
        '{\n'
        '  "email": "krishnabhdas3@gmail.com",\n'
        '  "displayName": "Krishnabh Das",\n'
        '  "role": "ADMIN",\n'
        '  "employeeId": null,\n'
        '  "employeeName": "Krishnabh Das"\n'
        '}',
        s["code"],
    ))
    story.append(Paragraph("GET /api/faculty/me/timetable  (or /api/faculty/{id}/timetable)", s["api_title"]))
    story.append(Preformatted(
        '{\n'
        '  "employeeId": 1,\n'
        '  "facultyName": "Priya Sharma",\n'
        '  "email": "faculty1@example.com",\n'
        '  "slots": [{\n'
        '    "scheduleId": 1, "courseId": 1,\n'
        '    "courseCode": "CS601", "courseName": "Distributed Systems",\n'
        '    "day": "Monday", "time": "09:00-10:30",\n'
        '    "room": "R101", "building": "Academic Block",\n'
        '    "specialisationCode": "TS",\n'
        '    "specialisationName": "Theory & Systems"\n'
        '  }]\n'
        '}',
        s["code"],
    ))
    story.append(Paragraph("GET /api/courses/{courseId}/students", s["api_title"]))
    story.append(Preformatted(
        '{\n'
        '  "courseId": 1, "courseCode": "CS601",\n'
        '  "courseName": "Distributed Systems", "capacity": 40,\n'
        '  "students": [{\n'
        '    "studentId": 1, "rollNumber": "MT2026001",\n'
        '    "firstName": "Asha", "lastName": "Rao",\n'
        '    "email": "asha.rao@example.com", "cgpa": 3.6\n'
        '  }]\n'
        '}',
        s["code"],
    ))
    story.append(Paragraph("5.3 OAuth HTTP paths", s["h2"]))
    story.append(pretty_table(
        ["Path", "Purpose"],
        [
            ["/oauth2/authorization/google", "Start Google login"],
            ["/login/oauth2/code/google", "OAuth callback (redirect URI)"],
            ["POST /logout", "Invalidate session"],
        ],
        [70 * mm, w - 70 * mm],
        s,
    ))

    story.append(PageBreak())

    # ===== 6 BACKEND =====
    story.append(banner("6. Backend design", w))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("6.1 Package structure", s["h2"]))
    story.append(Preformatted(
        "edu.iiitb.esd.academicerp\n"
        "  controller/   Auth, Faculty, Course\n"
        "  service/      FacultyTimetableService\n"
        "  repository/   Spring Data JPA\n"
        "  entity/       tables + Role\n"
        "  dto/          API models\n"
        "  exception/    ApiExceptionHandler\n"
        "  security/     SecurityConfig, CustomOidcUserService\n"
        "  config/       SeedData",
        s["code"],
    ))
    story.append(Paragraph("6.2 Layering", s["h2"]))
    story.append(ArrowBoxes(["Controller", "Service\n(+ RBAC)", "Repository", "Entity → DTO"], w))
    story.append(Paragraph("Figure 5. Request processing layers.", s["cap"]))
    story.append(Paragraph("6.3 Timetable service logic", s["h2"]))
    for t in [
        "Resolve employeeId (own profile or path id with permission check).",
        "Load faculty_courses for that faculty → course IDs.",
        "Load course_schedule rows; attach specialization via specialisation_course.",
        "Sort by weekday then time; return FacultyTimetableResponse.",
    ]:
        story.append(Paragraph(f"• {t}", s["bullet"]))
    story.append(Paragraph("6.4 Key DTOs", s["h2"]))
    story.append(pretty_table(
        ["DTO", "Endpoint"],
        [
            ["AuthUserResponse", "GET /api/auth/me"],
            ["FacultySummaryResponse", "GET /api/faculty"],
            ["FacultyTimetableResponse + TimetableSlotResponse", "timetable APIs"],
            ["CourseStudentsResponse + StudentSummaryResponse", "students API"],
            ["ApiError", "4xx / validation bodies"],
        ],
        [75 * mm, w - 75 * mm],
        s,
    ))

    # ===== 7 FRONTEND =====
    story.append(Spacer(1, 3 * mm))
    story.append(banner("7. Frontend design", w))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "Vite + React on port 5173. AuthContext loads /api/auth/me. TimetableGrid renders "
        "day×time cells; clicking a chip loads StudentTable.",
        s["p"],
    ))
    story.append(pretty_table(
        ["Screen", "APIs called"],
        [
            ["LoginPage", "/oauth2/authorization/google"],
            ["TimetablePage (USER)", "/api/auth/me, /api/faculty/me/timetable, /api/courses/{id}/students"],
            ["TimetablePage (ADMIN)", "/api/faculty, /api/faculty/{id}/timetable, students API"],
        ],
        [40 * mm, w - 40 * mm],
        s,
    ))

    story.append(PageBreak())

    # ===== 8 RBAC =====
    story.append(banner("8. Authentication and RBAC", w))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "Google sign-in uses OIDC (openid, profile, email). CustomOidcUserService verifies "
        "email, upserts app_users, and returns AppUserPrincipal with ROLE_ADMIN or ROLE_USER.",
        s["p"],
    ))
    story.append(pretty_table(
        ["Rule", "Result"],
        [
            ["Email listed in ADMIN_EMAILS (.env)", "Role ADMIN"],
            ["Any other verified Google email", "Role USER (Normal User)"],
            ["employees.email matches login email", "Link employee_id for faculty timetable"],
        ],
        [70 * mm, w - 70 * mm],
        s,
    ))
    story.append(pretty_table(
        ["Capability", "ADMIN", "USER (faculty)"],
        [
            ["List all faculty", "Yes", "No"],
            ["View own timetable", "Yes*", "Yes"],
            ["View another faculty timetable", "Yes", "No (403)"],
            ["View students of taught course", "Yes", "Yes"],
            ["View students of other course", "Yes", "No (403)"],
        ],
        [55 * mm, 30 * mm, w - 85 * mm],
        s,
    ))
    story.append(Paragraph("* Admin typically uses the faculty picker rather than /me.", s["cap"]))

    # ===== 9 EXCEPTIONS =====
    story.append(banner("9. Exception handling", w))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "ApiExceptionHandler (@RestControllerAdvice) maps domain exceptions to ApiError JSON. "
        "Expected failures do not become unhandled 500 responses.",
        s["p"],
    ))
    story.append(pretty_table(
        ["Situation", "HTTP", "Mechanism"],
        [
            ["Not logged in", "401", "Security entry point / UnauthorizedAccessException"],
            ["Faculty accesses another faculty id", "403", "ForbiddenOperationException"],
            ["Unknown course or faculty", "404", "ResourceNotFoundException"],
            ["Bean validation / bad input", "400", "MethodArgumentNotValidException"],
            ["Unexpected server error", "500", "Generic handler message"],
        ],
        [55 * mm, 18 * mm, w - 73 * mm],
        s,
    ))

    # ===== 10 DEMO =====
    story.append(Spacer(1, 3 * mm))
    story.append(banner("10. Testing and demonstration", w))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("10.1 Normal flows", s["h2"]))
    story.append(Paragraph(
        "<b>Admin:</b> Google login → faculty dropdown → timetable with specialization/room → "
        "click course → student roster.<br/>"
        "<b>Faculty:</b> Google login (email = seeded employee) → own timetable only → roster.",
        s["p"],
    ))
    story.append(Paragraph("10.2 Exception flows", s["h2"]))
    story.append(Paragraph(
        "Unauthenticated API → 401; USER calling another faculty id → 403; unknown id → 404.",
        s["p"],
    ))
    story.append(Paragraph("10.3 Run instructions", s["h2"]))
    story.append(Preformatted(
        "cd backend\n"
        "Copy-Item .env.example .env   # GOOGLE_CLIENT_ID/SECRET, ADMIN_EMAILS\n"
        ".\\run-local.ps1\n\n"
        "cd ..\\frontend\n"
        "npm install\n"
        "npm run dev\n"
        "# open http://localhost:5173\n"
        "# GCP redirect: http://localhost:5173/login/oauth2/code/google",
        s["code"],
    ))
    story.append(Paragraph("10.4 Where to change for a new feature (viva)", s["h2"]))
    for t in [
        "New API field → entity + DTO + service mapping",
        "New endpoint → controller method + service",
        "New business rule → service (+ exception)",
        "New auth rule → SecurityConfig / @PreAuthorize",
        "New UI screen → pages/ + App.jsx route + api/client.js helper",
    ]:
        story.append(Paragraph(f"• {t}", s["bullet"]))

    story.append(PageBreak())

    # ===== 11 CONCLUSION =====
    story.append(banner("11. Conclusion and references", w))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "The project delivers Use Case 3.4 with a layered Spring Boot backend, React frontend, "
        "Google OAuth/OIDC RBAC (Admin and Normal User), and a complete database design "
        "(conceptual schema with attributes, OR mapping, and create/alter/insert scripts) "
        "aligned to the Academic ERP ERD subset. REST APIs for authentication, timetable, and "
        "enrollment listing are documented with sample JSON suitable for demonstration and viva.",
        s["p"],
    ))
    story.append(Paragraph(f"<b>GitHub (attach with this report):</b> {GITHUB}", s["p"]))
    story.append(Paragraph("References", s["h2"]))
    for t in [
        "Academic ERP Project Use Cases — Use Case 3.4 Faculty Display Timetable",
        "CSE513B ESD Project Deliverables handout",
        "Academic ERP Entity-Relationship Diagram (course reference)",
        "Spring Security OAuth2 Client / OIDC documentation",
        f"Project repository — {GITHUB}",
    ]:
        story.append(Paragraph(f"• {t}", s["bullet"]))

    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build()
