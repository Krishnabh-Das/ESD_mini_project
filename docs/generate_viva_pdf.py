"""
Generate docs/VIVA_NOTES.pdf (diagram-heavy viva sheet).
Source of truth for content narrative: VIVA_NOTES.md
Run:  python docs/generate_viva_pdf.py
"""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Flowable,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

OUT = Path(__file__).with_name("VIVA_NOTES.pdf")

INK = colors.HexColor("#1c2430")
MUTED = colors.HexColor("#5b6675")
ACCENT = colors.HexColor("#1f5f8b")
CARD = colors.HexColor("#f7fafc")
LINE = colors.HexColor("#cfd8e3")
ADMIN = colors.HexColor("#8a4b12")
USER = colors.HexColor("#1f6b4a")


class BoxDiagram(Flowable):
    """Horizontal boxes with arrows."""

    def __init__(self, labels, width, height=28 * mm):
        super().__init__()
        self.labels = labels
        self.width = width
        self.height = height

    def draw(self):
        c = self.canv
        n = len(self.labels)
        gap = 10
        box_w = (self.width - gap * (n - 1)) / n
        box_h = 16 * mm
        y = (self.height - box_h) / 2
        c.setStrokeColor(ACCENT)
        c.setFillColor(CARD)
        c.setLineWidth(1.2)
        for i, label in enumerate(self.labels):
            x = i * (box_w + gap)
            c.roundRect(x, y, box_w, box_h, 6, fill=1, stroke=1)
            c.setFillColor(INK)
            c.setFont("Helvetica-Bold", 8)
            lines = label.split("\n")
            ty = y + box_h / 2 + 3 * (len(lines) - 1)
            for line in lines:
                c.drawCentredString(x + box_w / 2, ty, line)
                ty -= 10
            if i < n - 1:
                ax1 = x + box_w + 1
                ax2 = x + box_w + gap - 1
                mid = y + box_h / 2
                c.setStrokeColor(ACCENT)
                c.line(ax1, mid, ax2, mid)
                c.line(ax2 - 4, mid + 3, ax2, mid)
                c.line(ax2 - 4, mid - 3, ax2, mid)


class TreeDiagram(Flowable):
    def __init__(self, title, branches, width, height=42 * mm):
        super().__init__()
        self.title = title
        self.branches = branches
        self.width = width
        self.height = height

    def draw(self):
        c = self.canv
        root_w, root_h = 46 * mm, 10 * mm
        rx = (self.width - root_w) / 2
        ry = self.height - root_h - 2
        c.setFillColor(ACCENT)
        c.setStrokeColor(ACCENT)
        c.roundRect(rx, ry, root_w, root_h, 5, fill=1, stroke=1)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 9)
        c.drawCentredString(rx + root_w / 2, ry + 3.2 * mm, self.title)

        n = len(self.branches)
        bw = (self.width - 8 * (n - 1)) / n
        bh = 18 * mm
        by = 2 * mm
        for i, text in enumerate(self.branches):
            bx = i * (bw + 8)
            c.setStrokeColor(LINE)
            c.setFillColor(CARD)
            c.line(rx + root_w / 2, ry, bx + bw / 2, by + bh)
            c.setStrokeColor(ACCENT)
            c.roundRect(bx, by, bw, bh, 5, fill=1, stroke=1)
            c.setFillColor(INK)
            c.setFont("Helvetica", 7.5)
            lines = text.split("\n")
            ty = by + bh - 5 * mm
            for line in lines:
                c.drawCentredString(bx + bw / 2, ty, line)
                ty -= 9


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "TitleX",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=18,
            textColor=INK,
            spaceAfter=4,
        ),
        "sub": ParagraphStyle(
            "SubX",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=10,
            textColor=MUTED,
            spaceAfter=10,
        ),
        "h": ParagraphStyle(
            "HX",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=13,
            textColor=ACCENT,
            spaceBefore=8,
            spaceAfter=6,
        ),
        "p": ParagraphStyle(
            "PX",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            textColor=INK,
            leading=13,
            spaceAfter=6,
        ),
        "cap": ParagraphStyle(
            "CapX",
            parent=base["Normal"],
            fontName="Helvetica-Oblique",
            fontSize=8.5,
            textColor=MUTED,
            spaceBefore=2,
            spaceAfter=8,
        ),
        "tiny": ParagraphStyle(
            "TinyX",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8,
            textColor=INK,
            leading=11,
        ),
    }


def section_banner(text, width):
    data = [[text]]
    t = Table(data, colWidths=[width])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), ACCENT),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 11),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("ROUNDEDCORNERS", [6, 6, 6, 6]),
            ]
        )
    )
    return t


def pretty_table(headers, rows, col_widths):
    data = [headers] + rows
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef5")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("TEXTCOLOR", (0, 0), (-1, -1), INK),
                ("GRID", (0, 0), (-1, -1), 0.5, LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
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
    )
    w = A4[0] - 32 * mm
    story = []

    story.append(Paragraph("Academic ERP — Viva Notes", s["title"]))
    story.append(
        Paragraph(
            "MT2026045 · Use Case 3.4 Faculty Display Timetable · Spring Boot + React + Google OAuth",
            s["sub"],
        )
    )

    story.append(section_banner("0 · Asked vs Built", w))
    story.append(Spacer(1, 4 * mm))
    story.append(
        Paragraph(
            "Faculty login → timetable (specialization + room) → select course → enrolled students. "
            "Only ERD tables needed for 3.4 + mandatory ADMIN/USER Google OAuth.",
            s["p"],
        )
    )

    story.append(section_banner("1 · Architecture", w))
    story.append(Spacer(1, 3 * mm))
    story.append(BoxDiagram(["Browser\nReact Vite", "Spring Boot\nREST + OAuth", "H2 DB\nJPA entities"], w))
    story.append(Paragraph("Request path: UI → proxied API/session → service → repositories.", s["cap"]))

    story.append(TreeDiagram(
        "Login outcome",
        [
            "ADMIN\nany faculty\ntimetable",
            "USER / Faculty\nown timetable\nown rosters",
            "Errors\n401 / 403 / 404\nempty grid OK",
        ],
        w,
    ))
    story.append(Paragraph("RBAC decided in CustomOAuth2UserService from ADMIN_EMAILS + employees.email.", s["cap"]))

    story.append(PageBreak())
    story.append(section_banner("2 · Database (subset)", w))
    story.append(Spacer(1, 3 * mm))
    story.append(
        Paragraph(
            "employees — faculty_courses — courses — course_schedule<br/>"
            "courses — specialisation_course — specialisation<br/>"
            "students — student_courses — courses<br/>"
            "app_users links Google email → role → optional employee",
            s["p"],
        )
    )
    story.append(
        pretty_table(
            ["Table", "Role in 3.4"],
            [
                ["employees / faculty_courses", "Who teaches what"],
                ["course_schedule", "Day, time, room, building"],
                ["specialisation*", "Label on timetable cell"],
                ["student_courses", "Roster after course click"],
                ["app_users", "OAuth identity + RBAC"],
            ],
            [55 * mm, w - 55 * mm],
        )
    )
    story.append(Paragraph("Scripts in database/ · runtime SeedData on empty H2.", s["cap"]))

    story.append(Spacer(1, 3 * mm))
    story.append(section_banner("3 · Spring Boot", w))
    story.append(Spacer(1, 3 * mm))
    story.append(BoxDiagram(["Controller", "Service", "Repository", "Entity"], w))
    story.append(Paragraph("DTOs leave the service; ApiExceptionHandler returns ApiError JSON.", s["cap"]))

    story.append(
        pretty_table(
            ["API", "Who", "Purpose"],
            [
                ["GET /api/auth/me", "any", "email, role, employeeId"],
                ["GET /api/faculty/me/timetable", "USER", "own slots"],
                ["GET /api/faculty/{id}/timetable", "ADMIN/self", "chosen faculty"],
                ["GET /api/faculty", "ADMIN", "faculty picker"],
                ["GET /api/courses/{id}/students", "ADMIN/teacher", "enrolled list"],
            ],
            [70 * mm, 28 * mm, w - 98 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(
        Paragraph(
            "<b>Change later?</b> new field → entity+DTO+service · new endpoint → controller+service · "
            "new rule → service/exception · new auth rule → SecurityConfig / @PreAuthorize",
            s["p"],
        )
    )

    story.append(PageBreak())
    story.append(section_banner("4 · React", w))
    story.append(Spacer(1, 3 * mm))
    story.append(BoxDiagram(["LoginPage", "AuthContext\n/api/auth/me", "TimetablePage", "Course roster"], w))
    story.append(Paragraph("Vite :5173 proxies /api and OAuth paths to :8080. credentials: include.", s["cap"]))

    story.append(
        pretty_table(
            ["Screen / piece", "Calls"],
            [
                ["LoginPage", "/oauth2/authorization/google"],
                ["TimetablePage USER", "/api/faculty/me/timetable"],
                ["TimetablePage ADMIN", "/api/faculty + /api/faculty/{id}/timetable"],
                ["Course click", "/api/courses/{id}/students"],
                ["TimetableGrid chip", "shows code, room, specialization"],
            ],
            [50 * mm, w - 50 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(
        Paragraph(
            "<b>UI path:</b> Login → role banner → (admin faculty dropdown) → day×time grid → "
            "click chip → student table.",
            s["p"],
        )
    )
    story.append(
        Paragraph(
            "<b>Change later?</b> api/client.js helper · pages/ + App route · TimetableGrid cell · AuthContext.",
            s["p"],
        )
    )

    story.append(Spacer(1, 4 * mm))
    story.append(section_banner("5 · Demo checklist", w))
    story.append(Spacer(1, 3 * mm))
    story.append(
        Paragraph(
            "1) Fill backend/.env · 2) run-local.ps1 · 3) npm run dev · "
            "4) Admin Google → pick faculty → open course · "
            "5) Faculty Google → only own timetable · "
            "6) Optional: USER hits another faculty id → 403",
            s["p"],
        )
    )
    story.append(
        Paragraph(
            "Source MD: docs/VIVA_NOTES.md · Regenerate PDF: python docs/generate_viva_pdf.py",
            s["cap"],
        )
    )

    doc.build(story)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build()
