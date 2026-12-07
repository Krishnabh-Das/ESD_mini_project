# Academic ERP — Faculty Display Timetable (Use Case 3.4)

**Roll:** MT2026045  
**Course:** CSE513B Enterprise Software Development

Faculty signs in with Google, sees the timetable for courses they teach (specialization + room), and can open a course to view enrolled students.

## Structure

```
backend/     Spring Boot API (Java 17, JPA, H2, Google OAuth + RBAC)
frontend/    React (Vite) web UI
database/    create / alter / insert SQL scripts
docs/        Viva notes (MD source + generated PDF)
```

## Roles

| Role  | Who                         | What they can do                                         |
|-------|-----------------------------|----------------------------------------------------------|
| ADMIN | Email listed in ADMIN_EMAILS| Pick any faculty, view their timetable and course roster |
| USER  | Faculty Google email        | View own timetable and enrolled students of own courses  |

Seeded faculty emails (change SeedData / `.env` to your real Google accounts):

- `faculty1@example.com` — Priya Sharma
- `faculty2@example.com` — Arjun Mehta
- `admin@example.com` — sample admin employee (use a real Google email in `ADMIN_EMAILS`)

## Setup

### 1. Google OAuth

1. Create an OAuth 2.0 Web client in Google Cloud Console.
2. Authorized redirect URI: `http://localhost:5173/login/oauth2/code/google`
3. Copy `backend/.env.example` → `backend/.env` and fill:

```
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
GOOGLE_REDIRECT_URI=http://localhost:5173/login/oauth2/code/google
ADMIN_EMAILS=your-admin@gmail.com
```

Update `SeedData` faculty emails (or DB) so Normal User Google accounts match employee emails.

### 2. Backend

```powershell
cd backend
.\run-local.ps1
```

API: `http://localhost:8080`

### 3. Frontend

```powershell
cd frontend
npm install
npm run dev
```

UI: `http://localhost:5173`

## Main APIs

- `GET /api/auth/me`
- `GET /api/faculty/me/timetable`
- `GET /api/faculty/{employeeId}/timetable`
- `GET /api/faculty` (ADMIN)
- `GET /api/courses/{courseId}/students`

## Docs / submission

- **Project report (submit this + GitHub link):** [`docs/MT2026045_Project_Report.pdf`](docs/MT2026045_Project_Report.pdf)  
  This single PDF covers software, database design (class diagram, OR mapping, SQL appendix), and demo notes.  
  Source: [`docs/PROJECT_REPORT.md`](docs/PROJECT_REPORT.md) — regenerate with `python docs/generate_project_report_pdf.py`
- Viva notes: [`docs/VIVA_NOTES.md`](docs/VIVA_NOTES.md) / [`docs/VIVA_NOTES.pdf`](docs/VIVA_NOTES.pdf)
