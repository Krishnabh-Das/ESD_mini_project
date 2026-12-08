# Academic ERP — Faculty Display Timetable (Use Case 3.4)

**Roll:** MT2026045  
**Course:** CSE513B Enterprise Software Development

Faculty signs in with Google, sees the timetable for courses they teach (specialization + room), and can open a course to view enrolled students.

## Structure

```
backend/     Spring Boot API (Java 17, JPA, H2, Google OAuth + RBAC)
frontend/    React (Vite) web UI
database/    create / alter / insert SQL scripts
```

## Roles

| Role  | Who                                      | What they can do                                         |
|-------|------------------------------------------|----------------------------------------------------------|
| ADMIN | `krishnabhdas3@gmail.com` (`ADMIN_EMAILS`) | Pick any faculty, view their timetable and course roster |
| USER  | `krishnabhdas6@gmail.com` (seeded faculty) | View own timetable and enrolled students of own courses  |

Demo accounts (must be Google Test users on the OAuth consent screen):

- `krishnabhdas3@gmail.com` — Admin
- `krishnabhdas6@gmail.com` — Faculty (Priya Sharma)
- `faculty2@example.com` — second faculty for Admin picker demos (no Google login)

Any other Google account (for example a student email) is rejected at OAuth login.

## Setup

### 1. Google OAuth

1. Create an OAuth 2.0 Web client in Google Cloud Console.
2. Authorized redirect URI: `http://localhost:5173/login/oauth2/code/google`
3. Copy `backend/.env.example` → `backend/.env` and fill:

```
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
GOOGLE_REDIRECT_URI=http://localhost:5173/login/oauth2/code/google
ADMIN_EMAILS=krishnabhdas3@gmail.com
```

If you change seed emails, wipe the local H2 store (`backend/data/`) so `SeedData` reloads.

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

## Submission

Submit the project report PDF separately, together with this GitHub link:

https://github.com/Krishnabh-Das/ESD_mini_project

The report covers the software, database design (class diagram, OR mapping, and SQL), and demonstration notes.
