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
        t = y / max(h - 1, 1)
        r = int(BG[0] * (1 - t) + BG2[0] * t)
        g = int(BG[1] * (1 - t) + BG2[1] * t)
        b = int(BG[2] * (1 - t) + BG2[2] * t)
        for x in range(w):
            px[x, y] = (r, g, b)
    return img


def chrome(draw, w, title="localhost:5173"):
    rounded(draw, (16, 14, w - 16, 52), 10, (248, 250, 252), LINE)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        draw.ellipse((28 + i * 18, 26, 40 + i * 18, 38), fill=c)
    draw.text((100, 24), title, fill=MUTED, font=font(14))


def save(img, name):
    path = OUT / name
    # Force 72 DPI so PDF embedders do not invent a wrong print size.
    img.save(path, "PNG", optimize=True, dpi=(72, 72))
    print(f"Wrote {path} ({img.size[0]}x{img.size[1]})")


def login_screen(error=False):
    # Compact canvas: card fills most of the frame (avoids washed-out empty sides).
    w, h = 920, 640
    img = gradient_bg((w, h))
    d = ImageDraw.Draw(img)
    chrome(d, w, "localhost:5173/login")

    card = (70, 70, w - 70, h - 40)
    rounded(d, card, 18, CARD, LINE, 1)

    d.text((110, 100), "ERP", fill=ACCENT, font=font(20, True))
    d.text((110, 130), "Academic ERP · Use Case 3.4", fill=MUTED, font=font(15))
    d.text((110, 175), "Faculty Timetable", fill=INK, font=font(34, True))
    d.text((110, 230), "Sign in with Google to view teaching slots, room details,", fill=MUTED, font=font(16))
    d.text((110, 254), "specialization, and enrolled students for each course.", fill=MUTED, font=font(16))

    y = 300
    if error:
        rounded(d, (110, y, w - 110, y + 72), 10, DANGER_BG, DANGER)
        d.text((125, y + 12), "This Google account is not authorized.", fill=DANGER, font=font(15, True))
        d.text((125, y + 38), "Use Admin (krishnabhdas3) or Faculty emails.", fill=DANGER, font=font(14))
        y += 92

    rounded(d, (110, y, w - 110, y + 54), 12, ACCENT)
    d.text((w / 2 - 95, y + 15), "Continue with Google", fill=WHITE, font=font(18, True))
    y += 78

    d.text((110, y), "Admin — krishnabhdas3@gmail.com (view any faculty)", fill=MUTED, font=font(14))
    d.text((110, y + 26), "Faculty — krishnabhdas6@gmail.com / jalehump56@gmail.com", fill=MUTED, font=font(14))
    d.text((110, y + 52), "Other Google accounts, including student emails, are rejected.", fill=MUTED, font=font(14))

    save(img, "login_unauthorized.png" if error else "login.png")


def app_shell(title_user, role, role_color, role_bg):
    w, h = 1100, 720
    img = gradient_bg((w, h))
    d = ImageDraw.Draw(img)
    chrome(d, w, "localhost:5173/")
    rounded(d, (24, 68, w - 24, h - 24), 16, CARD, LINE)
    d.text((48, 88), "Use Case 3.4 · Academic ERP", fill=MUTED, font=font(13))
    d.text((48, 110), "Faculty Display Timetable", fill=INK, font=font(26, True))
    rounded(d, (w - 150, 98, w - 48, 134), 10, WHITE, LINE)
    d.text((w - 130, 108), "Log out", fill=INK, font=font(14))

    rounded(d, (48, 160, w - 48, 204), 10, role_bg, role_color)
    d.text((64, 172), f"{role}  ·  {title_user}", fill=role_color, font=font(15, True))
    return img, d, w, h


def draw_timetable(d, x, y, slots):
    days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
    times = ["09:00", "11:00", "14:00"]
    col_w, row_h = 145, 68
    d.text((x, y - 22), "Timetable grid (specialisation + room)", fill=MUTED, font=font(13))
    for i, day in enumerate(days):
        rounded(d, (x + 70 + i * col_w, y, x + 70 + (i + 1) * col_w - 6, y + 28), 6, ACCENT_SOFT, LINE)
        d.text((x + 95 + i * col_w, y + 6), day, fill=ACCENT, font=font(13, True))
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
    d.text((48, 224), "View faculty", fill=MUTED, font=font(13))
    rounded(d, (145, 216, 520, 252), 8, WHITE, LINE)
    d.text((158, 226), "Priya Sharma (krishnabhdas6@gmail.com)", fill=INK, font=font(13))
    d.text((48, 270), "Timetable · Priya Sharma", fill=INK, font=font(18, True))
    d.text((48, 296), "krishnabhdas6@gmail.com", fill=MUTED, font=font(13))
    rounded(d, (48, 322, 140, 348), 12, ACCENT_SOFT)
    d.text((62, 328), "2 courses", fill=ACCENT, font=font(12, True))
    rounded(d, (152, 322, 240, 348), 12, ACCENT_SOFT)
    d.text((166, 328), "4 slots", fill=ACCENT, font=font(12, True))
    draw_timetable(
        d,
        48,
        375,
        [
            {"col": 0, "row": 0, "code": "CS601", "spec": "TS", "room": "R101"},
            {"col": 2, "row": 0, "code": "CS601", "spec": "TS", "room": "R101"},
            {"col": 0, "row": 2, "code": "CS603", "spec": "TS, DS", "room": "R105"},
            {"col": 4, "row": 2, "code": "CS603", "spec": "TS, DS", "room": "R105"},
        ],
    )
    d.text((48, 655), "Click a course cell to open the enrolled students list.", fill=MUTED, font=font(13))
    save(img, "admin_timetable.png")


def faculty_timetable():
    img, d, w, h = app_shell("krishnabhdas6@gmail.com · Priya Sharma", "FACULTY (USER)", USER, USER_BG)
    d.text((48, 230), "Timetable · Priya Sharma", fill=INK, font=font(18, True))
    d.text((48, 256), "Own timetable only — no faculty picker for Normal User", fill=MUTED, font=font(13))
    draw_timetable(
        d,
        48,
        300,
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
    d.text((48, 230), "Enrolled students · CS601", fill=INK, font=font(18, True))
    d.text((48, 256), "Distributed Systems · Theory & Systems · Room R101", fill=MUTED, font=font(13))
    rounded(d, (48, 288, 230, 314), 12, ACCENT_SOFT)
    d.text((62, 294), "4 enrolled / 40 capacity", fill=ACCENT, font=font(12, True))

    headers = ["Roll", "Name", "Email", "CGPA"]
    rows = [
        ["MT2026001", "Asha Rao", "asha.rao@example.com", "3.60"],
        ["MT2026002", "Vikram Singh", "vikram.s@example.com", "3.20"],
        ["MT2026003", "Neha Patel", "neha.p@example.com", "3.80"],
        ["MT2026005", "Isha Nair", "isha.n@example.com", "3.50"],
    ]
    cols = [140, 180, 300, 90]
    x0, y0 = 48, 340
    x = x0
    for i, hdg in enumerate(headers):
        rounded(d, (x, y0, x + cols[i] - 8, y0 + 30), 6, ACCENT_SOFT, LINE)
        d.text((x + 10, y0 + 7), hdg, fill=ACCENT, font=font(13, True))
        x += cols[i]
    for r, row in enumerate(rows):
        y = y0 + 38 + r * 44
        x = x0
        bg = (248, 251, 253) if r % 2 == 0 else WHITE
        for i, cell in enumerate(row):
            rounded(d, (x, y, x + cols[i] - 8, y + 38), 6, bg, LINE)
            d.text((x + 10, y + 10), cell, fill=INK, font=font(13))
            x += cols[i]
    save(img, "students_roster.png")


def api_panel(title, body_lines, status_color, filename):
    w, h = 860, 420
    img = Image.new("RGB", (w, h), (24, 32, 44))
    d = ImageDraw.Draw(img)
    rounded(d, (16, 16, w - 16, h - 16), 14, (30, 40, 54), (55, 70, 90))
    d.text((40, 36), title, fill=(160, 210, 230), font=font(16, True))
    rounded(d, (40, 68, 150, 96), 8, status_color)
    d.text((52, 74), body_lines[0], fill=WHITE, font=font(13, True))
    y = 118
    mono = font(15)
    for line in body_lines[1:]:
        d.text((40, y), line, fill=(220, 228, 236), font=mono)
        y += 24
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
