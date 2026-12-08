"""Generate UI/API screenshot PNGs for the project report (docs/_preview/)."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).with_name("_preview")
OUT.mkdir(exist_ok=True)

BG = (237, 242, 246)
BG2 = (217, 228, 239)
INK = (21, 32, 51)
MUTED = (90, 104, 122)
CARD = (255, 255, 255)
LINE = (205, 215, 227)
ACCENT = (26, 95, 122)
ACCENT_SOFT = (228, 241, 246)
ADMIN_BG = (248, 235, 224)
ADMIN = (154, 77, 15)
USER_BG = (228, 243, 236)
USER = (27, 107, 76)
DANGER_BG = (253, 236, 235)
DANGER = (155, 28, 28)
WHITE = (255, 255, 255)


def font(size, bold=False):
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def gradient_bg(size):
    img = Image.new("RGB", size, BG)
    px = img.load()
    w, h = size
    for y in range(h):
        for x in range(w):
            t = (x + y) / (w + h)
            r = int(BG[0] * (1 - t) + BG2[0] * t)
            g = int(BG[1] * (1 - t) + BG2[1] * t)
            b = int(BG[2] * (1 - t) + BG2[2] * t)
            # soft radial wash
            dx = (x - w * 0.12) / w
            dy = (y - h * 0.08) / h
            wash = max(0, 1 - (dx * dx + dy * dy) * 4)
            r = min(255, int(r + 18 * wash))
            g = min(255, int(g + 14 * wash))
            b = min(255, int(b + 12 * wash))
            px[x, y] = (r, g, b)
    return img


def chrome(draw, w, title="localhost:5173"):
    rounded(draw, (24, 18, w - 24, 58), 10, (248, 250, 252), LINE)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        draw.ellipse((40 + i * 18, 30, 52 + i * 18, 42), fill=c)
    draw.text((110, 28), title, fill=MUTED, font=font(14))


def save(img, name):
    path = OUT / name
    img.save(path, "PNG", optimize=True)
    print(f"Wrote {path}")


def login_screen(error=False):
    w, h = 1100, 720
    img = gradient_bg((w, h))
    d = ImageDraw.Draw(img)
    chrome(d, w, "localhost:5173/login")

    card = (300, 120, 800, 640)
    rounded(d, card, 18, CARD, LINE, 1)
    # soft shadow approximation
    d.rectangle((305, 645, 795, 648), fill=(220, 226, 232))

    d.text((340, 150), "ERP", fill=ACCENT, font=font(18, True))
    d.text((340, 178), "Academic ERP · Use Case 3.4", fill=MUTED, font=font(14))
    d.text((340, 220), "Faculty Timetable", fill=INK, font=font(36, True))
    d.text((340, 275), "Sign in with Google to view teaching slots,", fill=MUTED, font=font(16))
    d.text((340, 298), "room details, specialization, and enrolled students.", fill=MUTED, font=font(16))

    y = 340
    if error:
        rounded(d, (340, y, 760, y + 78), 10, DANGER_BG, DANGER)
        d.text((355, y + 12), "This Google account is not authorized.", fill=DANGER, font=font(14, True))
        d.text((355, y + 36), "Use Admin (krishnabhdas3) or Faculty (krishnabhdas6).", fill=DANGER, font=font(13))
        y += 96

    rounded(d, (340, y, 760, y + 52), 12, ACCENT)
    d.text((430, y + 14), "Continue with Google", fill=WHITE, font=font(18, True))
    y += 72

    d.text((340, y), "Admin — krishnabhdas3@gmail.com (view any faculty)", fill=MUTED, font=font(13))
    d.text((340, y + 24), "Faculty — krishnabhdas6@gmail.com (own timetable only)", fill=MUTED, font=font(13))
    d.text((340, y + 48), "Other Google accounts, including student emails, are rejected.", fill=MUTED, font=font(13))

    save(img, "login_unauthorized.png" if error else "login.png")


def app_shell(title_user, role, role_color, role_bg):
    w, h = 1180, 780
    img = gradient_bg((w, h))
    d = ImageDraw.Draw(img)
    chrome(d, w, "localhost:5173/")
    # content card area
    rounded(d, (40, 80, w - 40, h - 30), 16, CARD, LINE)
    d.text((64, 100), "Use Case 3.4 · Academic ERP", fill=MUTED, font=font(13))
    d.text((64, 122), "Faculty Display Timetable", fill=INK, font=font(28, True))
    rounded(d, (w - 170, 110, w - 64, 148), 10, WHITE, LINE)
    d.text((w - 148, 120), "Log out", fill=INK, font=font(14))

    rounded(d, (64, 175, w - 64, 220), 10, role_bg, role_color)
    d.text((80, 188), f"{role}  ·  {title_user}", fill=role_color, font=font(15, True))
    return img, d, w, h


def draw_timetable(d, x, y, slots):
    days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
    times = ["09:00", "11:00", "14:00"]
    col_w, row_h = 150, 70
    # header
    d.text((x, y - 22), "Timetable grid (specialisation + room)", fill=MUTED, font=font(13))
    for i, day in enumerate(days):
        rounded(d, (x + 70 + i * col_w, y, x + 70 + (i + 1) * col_w - 6, y + 28), 6, ACCENT_SOFT, LINE)
        d.text((x + 90 + i * col_w, y + 6), day, fill=ACCENT, font=font(13, True))
    for r, t in enumerate(times):
        yy = y + 36 + r * row_h
        d.text((x, yy + 22), t, fill=MUTED, font=font(12))
        for c in range(5):
            box = (x + 70 + c * col_w, yy, x + 70 + (c + 1) * col_w - 6, yy + row_h - 8)
            rounded(d, box, 8, (248, 251, 253), LINE)
    for slot in slots:
        c, r = slot["col"], slot["row"]
        box = (
            x + 70 + c * col_w,
            y + 36 + r * row_h,
            x + 70 + (c + 1) * col_w - 6,
            y + 36 + r * row_h + row_h - 8,
        )
        rounded(d, box, 8, ACCENT_SOFT, ACCENT)
        d.text((box[0] + 8, box[1] + 8), slot["code"], fill=INK, font=font(13, True))
        d.text((box[0] + 8, box[1] + 28), slot["spec"], fill=ACCENT, font=font(11))
        d.text((box[0] + 8, box[1] + 44), slot["room"], fill=MUTED, font=font(11))


def admin_timetable():
    img, d, w, h = app_shell("krishnabhdas3@gmail.com", "ADMIN", ADMIN, ADMIN_BG)
    d.text((64, 240), "View faculty", fill=MUTED, font=font(13))
    rounded(d, (160, 232, 520, 268), 8, WHITE, LINE)
    d.text((172, 242), "Priya Sharma (krishnabhdas6@gmail.com)", fill=INK, font=font(13))
    d.text((64, 290), "Timetable · Priya Sharma", fill=INK, font=font(18, True))
    d.text((64, 316), "krishnabhdas6@gmail.com", fill=MUTED, font=font(13))
    rounded(d, (64, 345, 150, 372), 12, ACCENT_SOFT)
    d.text((78, 351), "2 courses", fill=ACCENT, font=font(12, True))
    rounded(d, (160, 345, 250, 372), 12, ACCENT_SOFT)
    d.text((174, 351), "4 slots", fill=ACCENT, font=font(12, True))
    draw_timetable(
        d,
        64,
        400,
        [
            {"col": 0, "row": 0, "code": "CS601", "spec": "TS", "room": "R101"},
            {"col": 2, "row": 0, "code": "CS601", "spec": "TS", "room": "R101"},
            {"col": 0, "row": 2, "code": "CS603", "spec": "TS, DS", "room": "R105"},
            {"col": 4, "row": 2, "code": "CS603", "spec": "TS, DS", "room": "R105"},
        ],
    )
    d.text((64, 640), "Click a course cell to open the enrolled students list.", fill=MUTED, font=font(13))
    save(img, "admin_timetable.png")


def faculty_timetable():
    img, d, w, h = app_shell("krishnabhdas6@gmail.com · Priya Sharma", "FACULTY (USER)", USER, USER_BG)
    d.text((64, 245), "Timetable · Priya Sharma", fill=INK, font=font(18, True))
    d.text((64, 272), "Own timetable only — no faculty picker for Normal User", fill=MUTED, font=font(13))
    draw_timetable(
        d,
        64,
        320,
        [
            {"col": 0, "row": 0, "code": "CS601", "spec": "TS", "room": "R101"},
            {"col": 2, "row": 0, "code": "CS601", "spec": "TS", "room": "R101"},
            {"col": 0, "row": 2, "code": "CS603", "spec": "TS, DS", "room": "R105"},
            {"col": 4, "row": 2, "code": "CS603", "spec": "TS, DS", "room": "R105"},
        ],
    )
    save(img, "faculty_timetable.png")


def students_roster():
    img, d, w, h = app_shell("krishnabhdas6@gmail.com · Priya Sharma", "FACULTY (USER)", USER, USER_BG)
    d.text((64, 245), "Enrolled students · CS601", fill=INK, font=font(18, True))
    d.text((64, 272), "Distributed Systems · Theory & Systems · Room R101", fill=MUTED, font=font(13))
    rounded(d, (64, 305, 220, 332), 12, ACCENT_SOFT)
    d.text((78, 311), "4 enrolled / 40 capacity", fill=ACCENT, font=font(12, True))

    headers = ["Roll", "Name", "Email", "CGPA"]
    rows = [
        ["MT2026001", "Asha Rao", "asha.rao@example.com", "3.60"],
        ["MT2026002", "Vikram Singh", "vikram.s@example.com", "3.20"],
        ["MT2026003", "Neha Patel", "neha.p@example.com", "3.80"],
        ["MT2026005", "Isha Nair", "isha.n@example.com", "3.50"],
    ]
    cols = [140, 180, 280, 80]
    x0, y0 = 64, 360
    x = x0
    for i, hdg in enumerate(headers):
        rounded(d, (x, y0, x + cols[i] - 8, y0 + 30), 6, ACCENT_SOFT, LINE)
        d.text((x + 10, y0 + 7), hdg, fill=ACCENT, font=font(13, True))
        x += cols[i]
    for r, row in enumerate(rows):
        y = y0 + 38 + r * 42
        x = x0
        bg = (248, 251, 253) if r % 2 == 0 else WHITE
        for i, cell in enumerate(row):
            rounded(d, (x, y, x + cols[i] - 8, y + 36), 6, bg, LINE)
            d.text((x + 10, y + 9), cell, fill=INK, font=font(13))
            x += cols[i]
    save(img, "students_roster.png")


def api_panel(title, body_lines, status_color, filename):
    w, h = 900, 520
    img = Image.new("RGB", (w, h), (24, 32, 44))
    d = ImageDraw.Draw(img)
    rounded(d, (20, 20, w - 20, h - 20), 14, (30, 40, 54), (55, 70, 90))
    d.text((44, 40), title, fill=(160, 210, 230), font=font(16, True))
    rounded(d, (44, 72, 140, 98), 8, status_color)
    d.text((56, 78), body_lines[0], fill=WHITE, font=font(13, True))
    y = 120
    mono = font(14)
    for line in body_lines[1:]:
        d.text((44, y), line, fill=(220, 228, 236), font=mono)
        y += 22
    save(img, filename)


def main():
    login_screen(False)
    login_screen(True)
    admin_timetable()
    faculty_timetable()
    students_roster()
    api_panel(
        "GET /api/faculty/me/timetable",
        [
            "200 OK",
            "{",
            '  "employeeId": 1,',
            '  "facultyName": "Priya Sharma",',
            '  "email": "krishnabhdas6@gmail.com",',
            '  "slots": [',
            '    { "courseCode": "CS601", "day": "Monday",',
            '      "time": "09:00-10:30", "room": "R101",',
            '      "specialisationName": "Theory & Systems" }',
            "  ]",
            "}",
        ],
        (39, 140, 90),
        "api_timetable_ok.png",
    )
    api_panel(
        "GET /api/faculty/2/timetable  (as Faculty USER)",
        [
            "403 Forbidden",
            "{",
            '  "timestamp": "2026-12-08T16:30:00",',
            '  "status": 403,',
            '  "error": "Forbidden",',
            '  "message": "Faculty can only view their own timetable",',
            '  "path": "/api/faculty/2/timetable"',
            "}",
        ],
        (180, 60, 60),
        "api_forbidden.png",
    )
    api_panel(
        "GET /api/auth/me  (no session)",
        [
            "401 Unauthorized",
            "{",
            '  "status": 401,',
            '  "message": "Authentication required"',
            "}",
        ],
        (180, 120, 40),
        "api_unauthorized.png",
    )


if __name__ == "__main__":
    main()
