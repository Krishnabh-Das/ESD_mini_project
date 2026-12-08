"""
Generate docs/MT2026045_Project_Report.pdf — full academic mini-project report.
Source narrative: PROJECT_REPORT.md
Run: python docs/generate_screenshots.py && python docs/generate_project_report_pdf.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Flowable,
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from db_design_pdf import database_design_story
from db_design_pdf import sql_appendix_story
from db_design_pdf import styles as db_styles

OUT = Path(__file__).with_name("MT2026045_Project_Report.pdf")
PREVIEW = Path(__file__).with_name("_preview")
GITHUB = "https://github.com/Krishnabh-Das/ESD_mini_project"

INK = colors.HexColor("#152033")
MUTED = colors.HexColor("#5a687a")
ACCENT = colors.HexColor("#1a5f7a")
SOFT = colors.HexColor("#e4eef3")
HEADER_BG = colors.HexColor("#1a5f7a")
LINE = colors.HexColor("#b8c7d4")
WHITE = colors.white
ROW_ALT = colors.HexColor("#f5f8fa")


class ArrowBoxes(Flowable):
    def __init__(self, labels, width, height=22 * mm):
        super().__init__()
        self.labels = labels
        self.width = width
        self.height = height

    def draw(self):
        c = self.canv
        n = len(self.labels)
        gap = 6
        bw = (self.width - gap * (n - 1)) / n
        bh = 12 * mm
        y = (self.height - bh) / 2
        for i, label in enumerate(self.labels):
            x = i * (bw + gap)
            c.setFillColor(SOFT)
            c.setStrokeColor(ACCENT)
            c.roundRect(x, y, bw, bh, 4, fill=1, stroke=1)
            c.setFillColor(INK)
            c.setFont("Helvetica-Bold", 6.5)
            lines = label.split("\n")
            ty = y + bh / 2 + 3.2 * (len(lines) - 1)
            for line in lines:
                c.drawCentredString(x + bw / 2, ty, line)
                ty -= 8
            if i < n - 1:
                mid = y + bh / 2
                c.setStrokeColor(ACCENT)
                c.setLineWidth(1.1)
                c.line(x + bw + 1, mid, x + bw + gap - 1, mid)
                c.line(x + bw + gap - 4, mid + 3, x + bw + gap - 1, mid)
                c.line(x + bw + gap - 4, mid - 3, x + bw + gap - 1, mid)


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
        "h2": ParagraphStyle(
            "h2", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=10.5, textColor=INK, spaceBefore=6, spaceAfter=3,
        ),
        "p": ParagraphStyle(
            "p", parent=base["Normal"], fontName="Helvetica",
            fontSize=9, textColor=INK, leading=12.2, alignment=TA_JUSTIFY, spaceAfter=3,
        ),
        "bullet": ParagraphStyle(
            "b", parent=base["Normal"], fontName="Helvetica",
            fontSize=8.5, textColor=INK, leading=11, leftIndent=6, spaceAfter=1,
        ),
        "cap": ParagraphStyle(
            "cap", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=7.5, textColor=MUTED, spaceBefore=1, spaceAfter=4, alignment=TA_CENTER,
        ),
    }


class SectionHead(Flowable):
    def __init__(self, text, width):
        super().__init__()
        self.text = text
        self.box_width = width
        self.height = 10 * mm
        self.width = width

    def wrap(self, aw, ah):
        return self.box_width, self.height

    def draw(self):
        c = self.canv
        c.setFillColor(HEADER_BG)
        c.rect(0, 0, self.box_width, self.height, fill=1, stroke=0)
        c.setFillColor(WHITE)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(10, 3.2 * mm, self.text)


def pretty_table(headers, rows, widths, s):
    head = [Paragraph(f"<b>{h}</b>", s["bullet"]) for h in headers]
    body = [[Paragraph(str(c), s["bullet"]) for c in row] for row in rows]
    data = [head] + body
    t = Table(data, colWidths=widths, repeatRows=1)
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), SOFT),
        ("GRID", (0, 0), (-1, -1), 0.4, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            cmds.append(("BACKGROUND", (0, i), (-1, i), ROW_ALT))
    t.setStyle(TableStyle(cmds))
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


def shot(name, width):
    path = PREVIEW / name
    if not path.exists():
        raise FileNotFoundError(f"Missing screenshot: {path}. Run generate_screenshots.py first.")
    # Keep aspect; cap height so pages stay compact.
    img = Image(str(path))
    img.drawWidth = width
    img.drawHeight = width * img.imageHeight / img.imageWidth
    max_h = 78 * mm
    if img.drawHeight > max_h:
        scale = max_h / img.drawHeight
        img.drawWidth *= scale
        img.drawHeight *= scale
    return img


def two_shots(left, right, width, s, cap_left, cap_right):
    half = (width - 4 * mm) / 2
    a = shot(left, half)
    b = shot(right, half)
    t = Table([[a, b], [Paragraph(cap_left, s["cap"]), Paragraph(cap_right, s["cap"])]],
              colWidths=[half + 2 * mm, half + 2 * mm])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 1),
        ("RIGHTPADDING", (0, 0), (-1, -1), 1),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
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
    story.append(Spacer(1, 14 * mm))
    story.append(Paragraph("International Institute of Information Technology Bangalore", s["cover_kicker"]))
    story.append(Paragraph("CSE513B — Enterprise Software Development", s["cover_kicker"]))
    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph("Mini Project Report", s["cover_title"]))
    story.append(Paragraph("Academic ERP: Faculty Display Timetable", s["cover_sub"]))
    story.append(Paragraph("Use Case 3.4", s["cover_sub"]))
    story.append(Spacer(1, 8 * mm))
    story.append(meta_table(w))
    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph(
        f"<b>GitHub repository (submit with this PDF):</b><br/>{GITHUB}",
        ParagraphStyle("subnote", parent=s["p"], alignment=TA_CENTER),
    ))
    story.append(Paragraph(
        "This report explains the software built for Use Case 3.4, database design (UML/ER, OR mapping, SQL), "
        "OAuth login, API abstraction and contracts, exception handling, technologies, and working screenshots.",
        s["cap"],
    ))

    story.append(PageBreak())

    # ===== 1 INTRO =====
    story.append(SectionHead("1. Introduction, problem statement, and modules", w))
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph(
        "<b>Problem statement (Use Case 3.4).</b> Ask the faculty to login and then display his "
        "timetable for all the courses (including specialization and room number) he teaches. "
        "If a faculty selects a particular course, then display all the students enrolled for that course.",
        s["p"],
    ))
    story.append(Paragraph(
        "The application is a focused Academic ERP slice: Google OAuth with Admin and Normal User roles, "
        "a React timetable UI, a layered Spring Boot API, and H2 persistence. Expected failures return "
        "structured 4xx responses rather than unhandled 500 errors.",
        s["p"],
    ))
    story.append(Paragraph("Demo accounts (separate Admin and Normal User emails)", s["h2"]))
    story.append(pretty_table(
        ["Email", "Role", "Capabilities"],
        [
            ["krishnabhdas3@gmail.com", "ADMIN", "Pick any faculty; view any timetable and roster"],
            ["krishnabhdas6@gmail.com", "USER (faculty)", "Priya Sharma — own timetable / own courses"],
            ["jalehump56@gmail.com", "USER (faculty)", "Arjun Mehta — own timetable / own courses"],
        ],
        [58 * mm, 32 * mm, w - 90 * mm],
        s,
    ))
    story.append(Paragraph(
        "Admin can pick either faculty in the dropdown to demo viewing another timetable. "
        "Student or unknown Google accounts are rejected at login.",
        s["p"],
    ))
    story.append(Paragraph("Features and modules implemented", s["h2"]))
    for t in [
        "Auth module — Google OIDC, session cookie, role resolution, logout",
        "Faculty timetable module — weekly slots with specialisation code/name and room/building",
        "Course roster module — enrolled students for a selected taught course",
        "Admin oversight — faculty list picker and inspection of any faculty timetable",
        "API and exception layer — DTO contracts, ApiExceptionHandler, frontend ApiError handling",
    ]:
        story.append(Paragraph(f"• {t}", s["bullet"]))
    story.append(Spacer(1, 2 * mm))
    story.append(pretty_table(
        ["Deliverable", "Coverage in this report"],
        [
            ["#1 Software (UI, backend, OAuth RBAC, non-happy path)", "Sections 1, 3, 4, 5"],
            ["#2a Conceptual UML/class diagram", "Section 2.1"],
            ["#2b OR mapping", "Section 2.2"],
            ["#2c create / alter / insert SQL", "Section 2.3 and Appendix A"],
            ["#3 Demo: normal + exception + Admin/User OAuth", "Sections 4 and 5"],
        ],
        [72 * mm, w - 72 * mm],
        s,
    ))
    story.append(ArrowBoxes(
        ["Browser\nReact :5173", "Spring Boot\nAPI + OIDC", "H2 Database\nJPA entities"],
        w,
    ))
    story.append(Paragraph("Figure 1. Request path. Vite proxies /api and OAuth onto port 5173.", s["cap"]))

    story.append(PageBreak())

    # ===== 2 DATABASE =====
    story.append(SectionHead("2. Database design (Deliverable #2)", w))
    story.append(Spacer(1, 2 * mm))
    db_s = db_styles()
    story.extend(database_design_story(
        db_s,
        w,
        figure_prefix="Figure",
        include_full_sql=False,
        separate_diagram_pages=True,
        headings={
            "conceptual": "2.1 Conceptual design — UML / ER class diagram",
            "logical": "2.2 Logical design — OR mapping of the class diagram",
            "class_table": "Class to table",
            "attr": "Attribute mapping",
            "assoc": "Association mapping",
            "schema": "Logical schema",
            "impl": "2.3 Implementation design — SQL scripts",
        },
    ))
    story.append(Paragraph(
        "Brief design note: <b>CourseSchedule</b> stores day/time/room for the grid; "
        "<b>SpecialisationCourse</b> attaches specialisation labels to courses; "
        "<b>StudentCourse</b> feeds the enrolled-student list; <b>AppUser</b> stores OAuth identity "
        "and role, optionally linked to <b>Employee</b> for faculty accounts.",
        s["p"],
    ))

    story.append(PageBreak())

    # ===== 3 OAUTH / API =====
    story.append(SectionHead("3. OAuth login, API abstraction, contracts, exceptions", w))
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph("3.1 OAuth login flow", s["h2"]))
    story.append(Paragraph(
        "The React login page starts Google sign-in at <b>/oauth2/authorization/google</b>. "
        "After consent, Google redirects to <b>/login/oauth2/code/google</b>. "
        "<b>CustomOidcUserService</b> loads the OIDC profile and authorises the account:",
        s["p"],
    ))
    for t in [
        "Require a verified email from Google",
        "If email is listed in ADMIN_EMAILS (krishnabhdas3@gmail.com) → role ADMIN",
        "Else if email matches a seeded employees.email (krishnabhdas6@gmail.com or jalehump56@gmail.com) → role USER linked to that faculty",
        "Else reject with OAuth error unauthorized_user (student / unknown account cannot enter as Admin or Faculty)",
        "On success, upsert app_users and redirect to the React app; on unauthorized failure, redirect to /login?error=unauthorized",
    ]:
        story.append(Paragraph(f"• {t}", s["bullet"]))
    story.append(Spacer(1, 2 * mm))
    story.append(ArrowBoxes(
        ["Google\nOIDC", "CustomOidc\nUserService", "Session\ncookie", "/api/auth/me\nrole + email"],
        w,
    ))
    story.append(Paragraph("Figure 2. OAuth success path and role resolution.", s["cap"]))

    story.append(Paragraph("3.2 API abstraction", s["h2"]))
    story.append(Paragraph(
        "Backend layering keeps HTTP, security, and persistence separate: "
        "<b>Controller</b> (routing, validation, @PreAuthorize) → <b>Service</b> (RBAC and domain rules) → "
        "<b>Repository</b> (Spring Data JPA) → <b>Entity</b> → response <b>DTO</b>. "
        "The frontend abstracts HTTP in <b>frontend/src/api/client.js</b> (<b>apiFetch</b> with "
        "<b>credentials: include</b>), so pages call typed helpers such as <b>getMyTimetable()</b> "
        "and receive either JSON or an <b>ApiError</b>.",
        s["p"],
    ))
    story.append(ArrowBoxes(
        ["Controller", "Service\n+ RBAC", "Repository", "DTO JSON"],
        w,
        height=20 * mm,
    ))
    story.append(Paragraph("Figure 3. Backend API abstraction layers.", s["cap"]))

    story.append(Paragraph("3.3 API contracts", s["h2"]))
    story.append(pretty_table(
        ["Method", "Path", "Roles", "Purpose"],
        [
            ["GET", "/api/auth/me", "ADMIN, USER", "Current user and role"],
            ["GET", "/api/faculty", "ADMIN", "Faculty list for picker"],
            ["GET", "/api/faculty/me/timetable", "linked USER", "Own timetable slots"],
            ["GET", "/api/faculty/{id}/timetable", "ADMIN or self", "Faculty timetable"],
            ["GET", "/api/courses/{id}/students", "ADMIN or teacher", "Enrolled students"],
        ],
        [16 * mm, 52 * mm, 30 * mm, w - 98 * mm],
        s,
    ))
    story.append(pretty_table(
        ["Capability", "ADMIN", "USER (faculty)"],
        [
            ["List all faculty", "Yes", "No (403)"],
            ["View own / selected timetable", "Yes (any)", "Own only"],
            ["View another faculty timetable", "Yes", "No (403)"],
            ["View students of taught course", "Yes", "Yes"],
            ["View students of other course", "Yes", "No (403)"],
        ],
        [55 * mm, 30 * mm, w - 85 * mm],
        s,
    ))

    story.append(Paragraph("3.4 Exception handling", s["h2"]))
    story.append(Paragraph(
        "<b>ApiExceptionHandler</b> maps expected failures to a shared <b>ApiError</b> body "
        "(timestamp, status, error, message, path, optional fieldErrors). Expected client/auth "
        "errors do not become HTTP 500.",
        s["p"],
    ))
    story.append(pretty_table(
        ["Situation", "HTTP", "Mechanism"],
        [
            ["Not logged in", "401", "Security entry point / UnauthorizedAccessException"],
            ["Unauthorized Google account at login", "OAuth fail", "unauthorized_user → login?error=unauthorized"],
            ["Faculty opens another faculty id", "403", "ForbiddenOperationException"],
            ["Faculty opens non-taught course roster", "403", "ForbiddenOperationException"],
            ["Unknown course or faculty", "404", "ResourceNotFoundException"],
            ["Unknown /api path", "404", "NoResourceFoundException"],
            ["Invalid path id / bad input", "400", "Type mismatch / @Positive validation"],
            ["Unsupported HTTP method", "405", "HttpRequestMethodNotSupportedException"],
            ["Unexpected server error", "500", "Generic handler (safe message)"],
        ],
        [58 * mm, 18 * mm, w - 76 * mm],
        s,
    ))

    story.append(PageBreak())

    # ===== 4 SCREENSHOTS =====
    story.append(SectionHead("4. Working application and API screenshots", w))
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph(
        "Representative screens of the running UI and API JSON contracts. Login uses the two configured "
        "Google accounts; unauthorized accounts see a clear login error.",
        s["p"],
    ))
    story.append(two_shots(
        "login.png",
        "login_unauthorized.png",
        w,
        s,
        "Figure 4. Login page with Admin/Faculty account guidance.",
        "Figure 5. Unauthorized Google / student account rejected at login.",
    ))
    story.append(two_shots(
        "admin_timetable.png",
        "faculty_timetable.png",
        w,
        s,
        "Figure 6. Admin view: faculty picker and timetable with specialisation + room.",
        "Figure 7. Faculty (Normal User): own timetable only, no faculty picker.",
    ))

    story.append(PageBreak())
    story.append(SectionHead("4. Working application and API screenshots (continued)", w))
    story.append(Spacer(1, 2 * mm))
    story.append(shot("students_roster.png", w * 0.92))
    story.append(Paragraph(
        "Figure 8. Selecting a course opens the enrolled students list (roll, name, email, CGPA).",
        s["cap"],
    ))
    story.append(two_shots(
        "api_timetable_ok.png",
        "api_forbidden.png",
        w,
        s,
        "Figure 9. API success: GET /api/faculty/me/timetable (200).",
        "Figure 10. API exception: faculty accessing another id (403).",
    ))
    story.append(shot("api_unauthorized.png", w * 0.72))
    story.append(Paragraph(
        "Figure 11. Unauthenticated API call returns 401 Authentication required.",
        s["cap"],
    ))

    story.append(PageBreak())

    # ===== 5 DEMO / TECH =====
    story.append(SectionHead("5. Demonstration notes, technologies, repository", w))
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph("Normal and exception demonstration", s["h2"]))
    story.append(Paragraph(
        "<b>Admin happy path:</b> sign in as krishnabhdas3@gmail.com → choose faculty → timetable "
        "shows specialisation and room → click a course → enrolled students.<br/>"
        "<b>Faculty happy path:</b> sign in as krishnabhdas6@gmail.com or jalehump56@gmail.com → "
        "own timetable only → click a taught course → roster.<br/>"
        "<b>Exception path:</b> unauthorized Google/student login blocked; unauthenticated API → 401; "
        "faculty calling another employee id or non-taught course → 403; unknown ids → 404; "
        "invalid ids → 400.",
        s["p"],
    ))
    story.append(Paragraph("Run locally", s["h2"]))
    story.append(Paragraph(
        "Copy <b>backend/.env.example</b> to <b>.env</b>, set Google client id/secret and "
        "<b>ADMIN_EMAILS=krishnabhdas3@gmail.com</b>. Start backend with <b>.\\run-local.ps1</b> and "
        "frontend with <b>npm run dev</b>. Open http://localhost:5173. Redirect URI: "
        "http://localhost:5173/login/oauth2/code/google. After changing seed emails, delete "
        "<b>backend/data/</b> so H2 reseeds.",
        s["p"],
    ))
    story.append(Paragraph("Places to change for a new feature", s["h2"]))
    for t in [
        "New API field: entity, DTO, and service mapping",
        "New endpoint: controller method and service",
        "New business rule: service and exception type",
        "New auth rule: SecurityConfig, CustomOidcUserService, or @PreAuthorize",
        "New UI screen: pages/, App.jsx route, and api/client.js helper",
    ]:
        story.append(Paragraph(f"• {t}", s["bullet"]))

    story.append(Paragraph("Technologies used", s["h2"]))
    story.append(pretty_table(
        ["Layer", "Technology"],
        [
            ["Frontend", "React 18, Vite, React Router"],
            ["Backend", "Spring Boot 3.3, Java 17, Spring Security OAuth2/OIDC"],
            ["Persistence", "Spring Data JPA, H2 (file DB for demo)"],
            ["Auth / RBAC", "Google OAuth 2.0 + OIDC, ADMIN vs USER roles"],
            ["Database scripts", "MySQL-style create / alter / insert SQL in database/"],
        ],
        [32 * mm, w - 32 * mm],
        s,
    ))
    story.append(Paragraph(
        f"<b>GitHub repository:</b> {GITHUB}<br/>"
        "Submit this PDF together with the GitHub link. Source code and SQL live in the repository; "
        "this report is the combined software + database-design deliverable for Use Case 3.4.",
        s["p"],
    ))

    story.append(PageBreak())
    story.append(SectionHead("Appendix A. Database scripts (implementation design)", w))
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph(
        "Implementation design for Deliverable #2. The same files are in <b>database/</b> "
        "(create_academic_erp.sql, alter_academic_erp.sql, insert_academic_erp.sql).",
        s["p"],
    ))
    story.extend(sql_appendix_story(db_s))

    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build()
