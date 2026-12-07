"""
Shared Deliverable #2 content: UML class diagram, OR mapping, logical schema, SQL.
Used by generate_project_report_pdf.py.
"""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Flowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent.parent
SQL_DIR = ROOT / "database"

INK = colors.HexColor("#152033")
MUTED = colors.HexColor("#5a687a")
ACCENT = colors.HexColor("#1a5f7a")
SOFT = colors.HexColor("#e4eef3")
HEADER_BG = colors.HexColor("#1a5f7a")
LINE = colors.HexColor("#b8c7d4")
PK = colors.HexColor("#0d3d4d")
WHITE = colors.white
ROW_ALT = colors.HexColor("#f5f8fa")
ASSOC = colors.HexColor("#8a4b08")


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
            fontSize=8.5, textColor=INK, leading=11, leftIndent=4, spaceAfter=1,
        ),
        "cap": ParagraphStyle(
            "cap", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=8, textColor=MUTED, spaceBefore=2, spaceAfter=6, alignment=TA_CENTER,
        ),
        "code": ParagraphStyle(
            "code", parent=base["Code"], fontName="Courier",
            fontSize=6.4, textColor=INK, leading=8.2, backColor=ROW_ALT,
            leftIndent=3, rightIndent=3, spaceBefore=1, spaceAfter=4,
        ),
        "toc": ParagraphStyle(
            "toc", parent=base["Normal"], fontName="Helvetica",
            fontSize=10, textColor=INK, leading=16, leftIndent=6,
        ),
        "small": ParagraphStyle(
            "small", parent=base["Normal"], fontName="Helvetica",
            fontSize=8, textColor=INK, leading=10.5, alignment=TA_LEFT,
        ),
    }


def _xml(text):
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def pretty_table(headers, rows, widths, s, font=8):
    cell = ParagraphStyle("cell", parent=s["bullet"], fontSize=font, leading=font + 2, leftIndent=0)
    head = [Paragraph(f"<b>{_xml(h)}</b>", cell) for h in headers]
    body = [[Paragraph(_xml(c), cell) for c in row] for row in rows]
    data = [head] + body
    t = Table(data, colWidths=widths, repeatRows=1)
    style_cmds = [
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
            style_cmds.append(("BACKGROUND", (0, i), (-1, i), ROW_ALT))
    t.setStyle(TableStyle(style_cmds))
    return t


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


class EntityBox(Flowable):
    """Logical table box: title + attribute lines (PK/FK)."""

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
    """Two-column layout of entity boxes."""

    def __init__(self, entities, width):
        super().__init__()
        self.width = width
        col_w = (width - 8 * mm) / 2
        self.boxes = [EntityBox(t, a, col_w) for t, a in entities]
        left_h = right_h = 0
        gap = 3 * mm
        self.placements = []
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


class UmlClassBox:
    def __init__(self, title, attrs, width, association=False):
        self.title = title
        self.attrs = attrs
        self.width = width
        self.association = association
        self.header_h = 6.4 * mm
        self.row_h = 3.5 * mm
        self.height = self.header_h + max(len(attrs), 1) * self.row_h + 1.4 * mm

    def draw_at(self, canv, x, y):
        w, h = self.width, self.height
        canv.setStrokeColor(ASSOC if self.association else ACCENT)
        canv.setLineWidth(1.1 if self.association else 1)
        if self.association:
            canv.setDash(1.5, 1.2)
        canv.setFillColor(WHITE)
        canv.rect(x, y, w, h, fill=1, stroke=1)
        canv.setDash()
        canv.setFillColor(ASSOC if self.association else HEADER_BG)
        canv.rect(x, y + h - self.header_h, w, self.header_h, fill=1, stroke=0)
        canv.setStrokeColor(ASSOC if self.association else ACCENT)
        canv.rect(x, y, w, h, fill=0, stroke=1)
        canv.setFillColor(WHITE)
        canv.setFont("Helvetica-Bold", 7)
        canv.drawCentredString(x + w / 2, y + h - self.header_h + 1.9 * mm, self.title)
        canv.setFont("Helvetica", 5.6)
        canv.setFillColor(INK)
        ty = y + h - self.header_h - self.row_h + 1.0 * mm
        for attr in self.attrs:
            canv.drawString(x + 1.4 * mm, ty, attr)
            ty -= self.row_h
        return (x, y, w, h)


def _mid_right(box):
    x, y, w, h = box
    return x + w, y + h / 2


def _mid_left(box):
    x, y, w, h = box
    return x, y + h / 2


def _mid_top(box):
    x, y, w, h = box
    return x + w / 2, y + h


def _mid_bottom(box):
    x, y, w, h = box
    return x + w / 2, y


def _draw_assoc(canv, p1, p2, left_mult, right_mult, dashed=False):
    canv.setStrokeColor(ACCENT)
    canv.setFillColor(INK)
    canv.setLineWidth(1)
    if dashed:
        canv.setDash(2, 1.5)
    canv.line(p1[0], p1[1], p2[0], p2[1])
    canv.setDash()
    canv.setFont("Helvetica-Bold", 6)
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    length = max((dx * dx + dy * dy) ** 0.5, 1)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    canv.drawString(p1[0] + ux * 3 + px * 3.2, p1[1] + uy * 3 + py * 3.2, left_mult)
    canv.drawRightString(p2[0] - ux * 3 + px * 3.2, p2[1] - uy * 3 + py * 3.2, right_mult)


def _label(canv, x, y, text):
    canv.setFillColor(INK)
    canv.setFont("Helvetica-Bold", 6.5)
    canv.drawCentredString(x, y, text)


class TeachingClassDiagram(Flowable):
    """UML classes for timetable: Department, Employee, FacultyCourse, Course, schedule, AppUser."""

    def __init__(self, width, height=108 * mm):
        super().__init__()
        self.width = width
        self.height = height

    def wrap(self, aw, ah):
        return self.width, self.height

    def draw(self):
        c = self.canv
        gap_x = 8 * mm
        col_w = (self.width - 3 * gap_x) / 4
        xs = [i * (col_w + gap_x) for i in range(4)]
        dept = UmlClassBox("Department", ["+ departmentId: Long", "+ name: String", "+ capacity: Integer"], col_w)
        emp = UmlClassBox("Employee", [
            "+ employeeId: Long", "+ firstName: String", "+ lastName: String",
            "+ email: String", "+ title: String", "+ photographPath: String",
            "+ department: Department",
        ], col_w)
        course = UmlClassBox("Course", [
            "+ courseId: Long", "+ courseCode: String", "+ name: String",
            "+ description: String", "+ academicYear: Integer", "+ term: String",
            "+ credits: Integer", "+ capacity: Integer",
        ], col_w)
        user = UmlClassBox("AppUser", [
            "+ id: Long", "+ email: String", "+ role: Role",
            "+ displayName: String", "+ employee: Employee",
        ], col_w)
        fac = UmlClassBox("FacultyCourse", ["+ id: Long", "+ faculty: Employee", "+ course: Course"], col_w, association=True)
        sched = UmlClassBox("CourseSchedule", [
            "+ id: Long", "+ course: Course", "+ timeSlot: String",
            "+ dayOfWeek: String", "+ room: String", "+ building: String",
        ], col_w)

        row1 = max(dept.height, emp.height, course.height, sched.height)
        row2 = max(user.height, fac.height)
        y2 = 10 * mm
        y1 = y2 + row2 + 18 * mm
        top1 = y1 + row1
        top2 = y2 + row2
        boxes = {
            "Department": dept.draw_at(c, xs[0], top1 - dept.height),
            "Employee": emp.draw_at(c, xs[1], top1 - emp.height),
            "Course": course.draw_at(c, xs[2], top1 - course.height),
            "CourseSchedule": sched.draw_at(c, xs[3], top1 - sched.height),
            "AppUser": user.draw_at(c, xs[1], top2 - user.height),
            "FacultyCourse": fac.draw_at(c, xs[2], top2 - fac.height),
        }
        # Shared horizontal connector height so unequal box heights do not slant the line.
        c.setStrokeColor(ACCENT)
        c.setLineWidth(1)
        dept_y = boxes["Department"][1] + boxes["Department"][3] / 2
        c.line(boxes["Department"][0] + boxes["Department"][2], dept_y, boxes["Employee"][0], dept_y)
        _label(c, boxes["Department"][0] + boxes["Department"][2] + 3.2 * mm, dept_y + 1.6 * mm, "1")
        _label(c, boxes["Employee"][0] - 3.2 * mm, dept_y + 1.6 * mm, "*")
        sched_y = boxes["CourseSchedule"][1] + boxes["CourseSchedule"][3] / 2
        c.line(boxes["Course"][0] + boxes["Course"][2], sched_y, boxes["CourseSchedule"][0], sched_y)
        _label(c, boxes["Course"][0] + boxes["Course"][2] + 3.2 * mm, sched_y + 1.6 * mm, "1")
        _label(c, boxes["CourseSchedule"][0] - 3.2 * mm, sched_y + 1.6 * mm, "*")
        _draw_assoc(c, _mid_bottom(boxes["Employee"]), _mid_top(boxes["AppUser"]), "0..1", "0..1")
        _draw_assoc(c, _mid_bottom(boxes["Course"]), _mid_top(boxes["FacultyCourse"]), "1", "*")
        # Employee 1 -- * FacultyCourse, routed in the gap without crossing AppUser
        em = boxes["Employee"]
        fc = boxes["FacultyCourse"]
        gap_y = (em[1] + fc[1] + fc[3]) / 2
        c.line(em[0] + em[2] - 4 * mm, em[1], em[0] + em[2] - 4 * mm, gap_y)
        c.line(em[0] + em[2] - 4 * mm, gap_y, fc[0] + 4 * mm, gap_y)
        c.line(fc[0] + 4 * mm, gap_y, fc[0] + 4 * mm, fc[1] + fc[3])
        _label(c, em[0] + em[2] - 8 * mm, em[1] - 3.2 * mm, "1")
        _label(c, fc[0] + 8 * mm, fc[1] + fc[3] + 1.4 * mm, "*")
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 6.5)
        c.drawString(0, 2.4 * mm, "FacultyCourse is the association class for Employee *--* Course.")
        c.drawString(0, 0.2 * mm, "Dashed header marks an association class. AppUser 0..1 links to Employee 0..1.")


class EnrollmentClassDiagram(Flowable):
    """UML classes for roster and specialisation."""

    def __init__(self, width, height=100 * mm):
        super().__init__()
        self.width = width
        self.height = height

    def wrap(self, aw, ah):
        return self.width, self.height

    def draw(self):
        c = self.canv
        gap_x = 12 * mm
        col_w = (self.width - 2 * gap_x) / 3
        xs = [i * (col_w + gap_x) for i in range(3)]
        student = UmlClassBox("Student", [
            "+ studentId: Long", "+ rollNumber: String", "+ firstName: String",
            "+ lastName: String", "+ email: String", "+ photographPath: String",
            "+ cgpa: Double", "+ totalCredits: Integer", "+ graduationYear: Integer",
        ], col_w)
        course = UmlClassBox("Course", [
            "+ courseId: Long", "+ courseCode: String", "+ name: String",
            "+ academicYear: Integer", "+ term: String", "+ credits: Integer", "+ capacity: Integer",
        ], col_w)
        spec = UmlClassBox("Specialisation", [
            "+ specialisationId: Long", "+ code: String", "+ name: String",
            "+ description: String", "+ academicYear: Integer", "+ creditsRequired: Integer",
        ], col_w)
        stu_c = UmlClassBox("StudentCourse", [
            "+ id: Long", "+ student: Student", "+ course: Course", "+ comments: String",
        ], col_w, association=True)
        spec_c = UmlClassBox("SpecialisationCourse", [
            "+ id: Long", "+ specialisation: Specialisation", "+ course: Course",
        ], col_w, association=True)

        row1 = max(student.height, course.height, spec.height)
        row2 = max(stu_c.height, spec_c.height)
        y2 = 10 * mm
        y1 = y2 + row2 + 18 * mm
        top1 = y1 + row1
        top2 = y2 + row2
        boxes = {
            "Student": student.draw_at(c, xs[0], top1 - student.height),
            "Course": course.draw_at(c, xs[1], top1 - course.height),
            "Specialisation": spec.draw_at(c, xs[2], top1 - spec.height),
            "StudentCourse": stu_c.draw_at(c, xs[0], top2 - stu_c.height),
            "SpecialisationCourse": spec_c.draw_at(c, xs[2], top2 - spec_c.height),
        }
        _draw_assoc(c, _mid_bottom(boxes["Student"]), _mid_top(boxes["StudentCourse"]), "1", "*")
        sc = boxes["StudentCourse"]
        co = boxes["Course"]
        c.setStrokeColor(ACCENT)
        c.setLineWidth(1)
        gap_y = (sc[1] + sc[3] + co[1]) / 2
        c.line(sc[0] + sc[2] - 4 * mm, sc[1] + sc[3], sc[0] + sc[2] - 4 * mm, gap_y)
        c.line(sc[0] + sc[2] - 4 * mm, gap_y, co[0] + 5 * mm, gap_y)
        c.line(co[0] + 5 * mm, gap_y, co[0] + 5 * mm, co[1])
        _label(c, sc[0] + sc[2] - 8 * mm, sc[1] + sc[3] + 1.4 * mm, "*")
        _label(c, co[0] + 9 * mm, co[1] - 3.2 * mm, "1")

        _draw_assoc(c, _mid_bottom(boxes["Specialisation"]), _mid_top(boxes["SpecialisationCourse"]), "1", "*")
        sp = boxes["SpecialisationCourse"]
        c.line(sp[0] + 4 * mm, sp[1] + sp[3], sp[0] + 4 * mm, gap_y)
        c.line(sp[0] + 4 * mm, gap_y, co[0] + co[2] - 5 * mm, gap_y)
        c.line(co[0] + co[2] - 5 * mm, gap_y, co[0] + co[2] - 5 * mm, co[1])
        _label(c, sp[0] + 8 * mm, sp[1] + sp[3] + 1.4 * mm, "*")
        _label(c, co[0] + co[2] - 9 * mm, co[1] - 3.2 * mm, "1")
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 6.5)
        c.drawString(0, 2.4 * mm, "StudentCourse realises Student *--* Course. SpecialisationCourse realises Course *--* Specialisation.")
        c.drawString(0, 0.2 * mm, "Selecting a timetable course uses StudentCourse to list enrolled students.")


class LogicalFkDiagram(Flowable):
    """Logical schema relationship diagram with FK names."""

    def __init__(self, width, height=92 * mm):
        super().__init__()
        self.width = width
        self.height = height

    def wrap(self, aw, ah):
        return self.width, self.height

    def draw(self):
        c = self.canv
        # Adjacent layout so every FK is a short orthogonal line.
        nodes = [
            ("departments", 0, 3),
            ("employees", 1, 3),
            ("app_users", 2, 3),
            ("faculty_courses", 0, 2),
            ("courses", 1, 2),
            ("course_schedule", 2, 2),
            ("specialisation", 0, 1),
            ("specialisation_course", 1, 1),
            ("student_courses", 2, 1),
            ("students", 2, 0),
        ]
        col_w = self.width / 3
        row_h = self.height / 4.4
        placed = {}
        bw, bh = col_w - 14 * mm, 9.2 * mm
        for name, col, row in nodes:
            x = col * col_w + 7 * mm
            y = 6 * mm + row * row_h
            c.setFillColor(SOFT)
            c.setStrokeColor(ACCENT)
            c.roundRect(x, y, bw, bh, 3, fill=1, stroke=1)
            c.setFillColor(INK)
            c.setFont("Helvetica-Bold", 7)
            c.drawCentredString(x + bw / 2, y + 3.2 * mm, name)
            placed[name] = (x, y, bw, bh)

        def hlink(left, right, label):
            a = placed[left]
            b = placed[right]
            y = a[1] + a[3] / 2
            c.setStrokeColor(ACCENT)
            c.line(a[0] + a[2], y, b[0], y)
            c.setFillColor(MUTED)
            c.setFont("Helvetica", 5.5)
            c.drawCentredString((a[0] + a[2] + b[0]) / 2, y + 1.5 * mm, label)

        def vlink(lower, upper, label):
            a = placed[lower]
            b = placed[upper]
            x = a[0] + a[2] / 2
            c.setStrokeColor(ACCENT)
            c.line(x, a[1] + a[3], x, b[1])
            c.setFillColor(MUTED)
            c.setFont("Helvetica", 5.5)
            c.drawString(x + 1.2 * mm, (a[1] + a[3] + b[1]) / 2, label)

        hlink("departments", "employees", "department_id")
        hlink("employees", "app_users", "employee_id")
        hlink("faculty_courses", "courses", "course_id")
        hlink("courses", "course_schedule", "course_id")
        hlink("specialisation", "specialisation_course", "specialisation_id")
        vlink("faculty_courses", "employees", "faculty_id")
        vlink("specialisation_course", "courses", "course_id")
        vlink("student_courses", "course_schedule", "course_id")
        vlink("students", "student_courses", "student_id")


LOGICAL_ENTITIES_1 = [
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

LOGICAL_ENTITIES_2 = [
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


def _sql_blocks(path):
    text = path.read_text(encoding="utf-8").replace("\t", "    ")
    # Keep each CREATE/INSERT group together when possible
    chunks = []
    current = []
    for line in text.splitlines():
        if line.startswith("CREATE ") or line.startswith("INSERT ") or line.startswith("--"):
            if current and (line.startswith("CREATE ") or line.startswith("INSERT ")):
                chunks.append("\n".join(current).rstrip())
                current = [line]
                continue
        current.append(line)
    if current:
        chunks.append("\n".join(current).rstrip())
    return [c for c in chunks if c.strip()]


def sql_story(s, title, filename):
    path = SQL_DIR / filename
    story = [Paragraph(title, s["h2"]), Paragraph(f"Source file: database/{filename}", s["bullet"])]
    for chunk in _sql_blocks(path):
        story.append(KeepTogether([Preformatted(chunk, s["code"]), Spacer(1, 1.2 * mm)]))
    return story


def sql_appendix_story(s):
    story = []
    story.extend(sql_story(s, "A.1 create_academic_erp.sql", "create_academic_erp.sql"))
    story.extend(sql_story(s, "A.2 alter_academic_erp.sql", "alter_academic_erp.sql"))
    story.extend(sql_story(s, "A.3 insert_academic_erp.sql", "insert_academic_erp.sql"))
    return story


def database_design_story(s, w, figure_prefix="Figure", headings=None, include_full_sql=True):
    """Flowables for Deliverable #2. figure_prefix is used in captions."""
    h = headings or {
        "intro": None,
        "conceptual": "4.1 Conceptual design — UML class diagram",
        "logical": "4.2 Logical design — OR mapping of the class diagram",
        "class_table": "Class to table",
        "attr": "Attribute to column mapping",
        "assoc": "Association mapping",
        "schema": "4.3 Logical schema (tables after OR mapping)",
        "impl": "4.4 Implementation design — SQL scripts",
    }
    story = []
    story.append(Paragraph(
        "Design follows the Academic ERP ERD and includes <b>only</b> classes needed for "
        "faculty timetable display and enrolled-student listing, plus AppUser for Google OAuth RBAC. "
        "Conceptual design is a UML class diagram. Logical design is the object-relational mapping "
        "of that diagram onto tables. Implementation design is the create / alter / insert SQL.",
        s["p"],
    ))

    story.append(Paragraph(h["conceptual"], s["h2"]))
    story.append(Paragraph(
        "Classes use the Java domain names from the backend entities. Association classes "
        "FacultyCourse, StudentCourse, and SpecialisationCourse realise many-to-many relationships. "
        "AppUser is linked optionally to Employee so a Google login can be resolved to a faculty record.",
        s["p"],
    ))
    story.append(TeachingClassDiagram(w))
    story.append(Paragraph(
        f"{figure_prefix} C1. Conceptual class diagram — timetable and RBAC classes.",
        s["cap"],
    ))
    story.append(EnrollmentClassDiagram(w))
    story.append(Paragraph(
        f"{figure_prefix} C2. Conceptual class diagram — enrollment and specialisation classes.",
        s["cap"],
    ))
    story.append(pretty_table(
        ["Association", "Multiplicity", "Meaning"],
        [
            ["Department — Employee", "1 — *", "A faculty member belongs to one department"],
            ["Employee — Course", "* — * via FacultyCourse", "A faculty teaches many courses"],
            ["Course — CourseSchedule", "1 — *", "A course has one or more timetable slots"],
            ["Course — Specialisation", "* — * via SpecialisationCourse", "A course may belong to specialisation(s)"],
            ["Student — Course", "* — * via StudentCourse", "Enrollment; used when a course is selected"],
            ["AppUser — Employee", "0..1 — 0..1", "OAuth identity may link to a faculty employee"],
        ],
        [48 * mm, 42 * mm, w - 90 * mm],
        s,
    ))

    story.append(Paragraph(h["logical"], s["h2"]))
    story.append(Paragraph(
        "Each class maps to a table. Simple attributes become columns. A 1:* association is a "
        "foreign key on the many side. A *:* association becomes a join table with two foreign keys "
        "and a uniqueness constraint. Optional 0..1 is a nullable foreign key.",
        s["p"],
    ))
    story.append(Paragraph(h["class_table"], s["h2"]))
    story.append(pretty_table(
        ["Class", "Table", "Primary key", "Mapping notes"],
        [
            ["Department", "departments", "department_id", "Independent entity"],
            ["Employee", "employees", "employee_id", "email UNIQUE; FK department_id"],
            ["Course", "courses", "course_id", "course_code UNIQUE"],
            ["FacultyCourse", "faculty_courses", "id", "Join table; UNIQUE(faculty_id, course_id)"],
            ["CourseSchedule", "course_schedule", "id", "FK course_id; H2-safe day/time names"],
            ["Specialisation", "specialisation", "specialisation_id", "code UNIQUE"],
            ["SpecialisationCourse", "specialisation_course", "id", "Join table; UNIQUE(specialisation_id, course_id)"],
            ["Student", "students", "student_id", "roll_number UNIQUE; email UNIQUE"],
            ["StudentCourse", "student_courses", "id", "Join table; UNIQUE(student_id, course_id)"],
            ["AppUser", "app_users", "id", "email UNIQUE; role; nullable FK employee_id"],
        ],
        [38 * mm, 40 * mm, 32 * mm, w - 110 * mm],
        s,
        font=7.5,
    ))

    story.append(Paragraph(h["attr"], s["h2"]))
    story.append(pretty_table(
        ["Class.attribute", "Table.column", "Type / constraint"],
        [
            ["Department.departmentId", "departments.department_id", "BIGINT PK identity"],
            ["Department.name", "departments.name", "VARCHAR(100) NOT NULL"],
            ["Department.capacity", "departments.capacity", "INT"],
            ["Employee.employeeId", "employees.employee_id", "BIGINT PK identity"],
            ["Employee.firstName", "employees.first_name", "VARCHAR(50) NOT NULL"],
            ["Employee.lastName", "employees.last_name", "VARCHAR(50) NOT NULL"],
            ["Employee.email", "employees.email", "VARCHAR(120) NOT NULL UNIQUE"],
            ["Employee.title", "employees.title", "VARCHAR(80)"],
            ["Employee.photographPath", "employees.photograph_path", "VARCHAR(255)"],
            ["Employee.department", "employees.department_id", "FK → departments, nullable"],
            ["Course.courseId", "courses.course_id", "BIGINT PK identity"],
            ["Course.courseCode", "courses.course_code", "VARCHAR(20) NOT NULL UNIQUE"],
            ["Course.name", "courses.name", "VARCHAR(120) NOT NULL"],
            ["Course.description", "courses.description", "VARCHAR(1000)"],
            ["Course.academicYear", "courses.academic_year", "INT"],
            ["Course.term", "courses.term", "VARCHAR(20)"],
            ["Course.credits", "courses.credits", "INT"],
            ["Course.capacity", "courses.capacity", "INT"],
            ["FacultyCourse.id", "faculty_courses.id", "BIGINT PK identity"],
            ["FacultyCourse.faculty", "faculty_courses.faculty_id", "FK → employees NOT NULL"],
            ["FacultyCourse.course", "faculty_courses.course_id", "FK → courses NOT NULL"],
            ["CourseSchedule.id", "course_schedule.id", "BIGINT PK identity"],
            ["CourseSchedule.course", "course_schedule.course_id", "FK → courses NOT NULL"],
            ["CourseSchedule.timeSlot", "course_schedule.time_slot", "VARCHAR(20) NOT NULL"],
            ["CourseSchedule.dayOfWeek", "course_schedule.day_of_week", "VARCHAR(20) NOT NULL"],
            ["CourseSchedule.room", "course_schedule.room", "VARCHAR(30)"],
            ["CourseSchedule.building", "course_schedule.building", "VARCHAR(50)"],
            ["Specialisation.specialisationId", "specialisation.specialisation_id", "BIGINT PK identity"],
            ["Specialisation.code", "specialisation.code", "VARCHAR(20) NOT NULL UNIQUE"],
            ["Specialisation.name", "specialisation.name", "VARCHAR(100) NOT NULL"],
            ["Specialisation.description", "specialisation.description", "VARCHAR(500)"],
            ["Specialisation.academicYear", "specialisation.academic_year", "INT"],
            ["Specialisation.creditsRequired", "specialisation.credits_required", "INT"],
            ["SpecialisationCourse.id", "specialisation_course.id", "BIGINT PK identity"],
            ["SpecialisationCourse.specialisation", "specialisation_course.specialisation_id", "FK → specialisation NOT NULL"],
            ["SpecialisationCourse.course", "specialisation_course.course_id", "FK → courses NOT NULL"],
            ["Student.studentId", "students.student_id", "BIGINT PK identity"],
            ["Student.rollNumber", "students.roll_number", "VARCHAR(20) NOT NULL UNIQUE"],
            ["Student.firstName", "students.first_name", "VARCHAR(50) NOT NULL"],
            ["Student.lastName", "students.last_name", "VARCHAR(50) NOT NULL"],
            ["Student.email", "students.email", "VARCHAR(120) NOT NULL UNIQUE"],
            ["Student.photographPath", "students.photograph_path", "VARCHAR(255)"],
            ["Student.cgpa", "students.cgpa", "DOUBLE"],
            ["Student.totalCredits", "students.total_credits", "INT"],
            ["Student.graduationYear", "students.graduation_year", "INT"],
            ["StudentCourse.id", "student_courses.id", "BIGINT PK identity"],
            ["StudentCourse.student", "student_courses.student_id", "FK → students NOT NULL"],
            ["StudentCourse.course", "student_courses.course_id", "FK → courses NOT NULL"],
            ["StudentCourse.comments", "student_courses.comments", "VARCHAR(500)"],
            ["AppUser.id", "app_users.id", "BIGINT PK identity"],
            ["AppUser.email", "app_users.email", "VARCHAR(120) NOT NULL UNIQUE"],
            ["AppUser.role", "app_users.role", "VARCHAR(20) NOT NULL; ADMIN or USER"],
            ["AppUser.displayName", "app_users.display_name", "VARCHAR(120)"],
            ["AppUser.employee", "app_users.employee_id", "FK → employees, nullable 0..1"],
        ],
        [58 * mm, 62 * mm, w - 120 * mm],
        s,
        font=7,
    ))
    story.append(Paragraph(
        "Naming note: H2 reserves DAY, TIME and YEAR, so the mapped columns are "
        "day_of_week, time_slot and academic_year.",
        s["p"],
    ))

    story.append(Paragraph(h["assoc"], s["h2"]))
    story.append(pretty_table(
        ["Class association", "OR mapping"],
        [
            ["Department 1 — * Employee", "FK employees.department_id → departments.department_id"],
            ["Employee 1 — * FacultyCourse", "FK faculty_courses.faculty_id → employees.employee_id"],
            ["Course 1 — * FacultyCourse", "FK faculty_courses.course_id → courses.course_id"],
            ["Course 1 — * CourseSchedule", "FK course_schedule.course_id → courses.course_id"],
            ["Specialisation 1 — * SpecialisationCourse", "FK specialisation_course.specialisation_id → specialisation.specialisation_id"],
            ["Course 1 — * SpecialisationCourse", "FK specialisation_course.course_id → courses.course_id"],
            ["Student 1 — * StudentCourse", "FK student_courses.student_id → students.student_id"],
            ["Course 1 — * StudentCourse", "FK student_courses.course_id → courses.course_id"],
            ["AppUser 0..1 — 0..1 Employee", "Nullable FK app_users.employee_id → employees.employee_id"],
            ["Employee * — * Course", "Join table faculty_courses + UNIQUE(faculty_id, course_id)"],
            ["Student * — * Course", "Join table student_courses + UNIQUE(student_id, course_id)"],
            ["Course * — * Specialisation", "Join table specialisation_course + UNIQUE(specialisation_id, course_id)"],
        ],
        [62 * mm, w - 62 * mm],
        s,
        font=7.5,
    ))

    story.append(PageBreak())
    story.append(Paragraph(h["schema"], s["h2"]))
    story.append(Paragraph(
        "The diagrams below are the relational schema produced by the OR mapping. "
        "PK columns are bold; FK columns are italic. This is logical/physical table design, "
        "distinct from the conceptual class diagram above.",
        s["p"],
    ))
    story.append(Paragraph(
        "Foreign keys after mapping are listed in the association-mapping table above. "
        "The table boxes below show the resulting logical schema.",
        s["p"],
    ))
    story.append(SchemaPage(LOGICAL_ENTITIES_1, w))
    story.append(Paragraph(f"{figure_prefix} L1a. Logical schema tables (part 1) — PK bold, FK italic.", s["cap"]))
    story.append(SchemaPage(LOGICAL_ENTITIES_2, w))
    story.append(Paragraph(f"{figure_prefix} L1b. Logical schema tables (part 2).", s["cap"]))

    story.append(Paragraph(h["impl"], s["h2"]))
    story.append(pretty_table(
        ["Script", "Role"],
        [
            ["database/create_academic_erp.sql", "CREATE TABLE with PK, FK, UNIQUE, named constraints"],
            ["database/alter_academic_erp.sql", "Lookup indexes for faculty, course, and email"],
            ["database/insert_academic_erp.sql", "Seed departments, faculty, schedules, enrollments, users"],
        ],
        [62 * mm, w - 62 * mm],
        s,
    ))
    story.append(Paragraph(
        "Runtime demo uses H2 with JPA ddl-auto=update. SeedData inserts the same logical "
        "rows as insert_academic_erp.sql. The create script defines tables, keys, and uniqueness. "
        "The alter script adds lookup indexes. The insert script seeds the demo dataset.",
        s["p"],
    ))
    if include_full_sql:
        story.extend(sql_story(s, "create_academic_erp.sql", "create_academic_erp.sql"))
        story.extend(sql_story(s, "alter_academic_erp.sql", "alter_academic_erp.sql"))
        story.extend(sql_story(s, "insert_academic_erp.sql", "insert_academic_erp.sql"))
    else:
        story.append(Paragraph(
            "The complete create, alter, and insert scripts are reproduced in Appendix A so this "
            "single project report also serves as the database-design deliverable.",
            s["p"],
        ))
    return story
