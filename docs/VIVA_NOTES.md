# Academic ERP — Viva Notes (Use Case 3.4)

**Roll:** MT2026045  
**Use case:** Faculty Display Timetable  
**Stack:** Spring Boot + React (Vite) + Google OAuth (ADMIN / USER)

> Edit this MD first. Regenerate `VIVA_NOTES.pdf` after changes.

---

## 0. What was asked

Faculty logs in → see timetable of courses they teach (specialization + room) → select a course → see enrolled students.

Given Academic ERP ERD → implement only the tables needed for 3.4 + mandatory Google OAuth RBAC.

---

## 1. Big picture

```text
┌────────────┐     HTTPS/session      ┌────────────────┐      JPA       ┌─────────┐
│  Browser   │ ─────────────────────► │  Spring Boot   │ ─────────────► │   H2    │
│ React Vite │ ◄───────────────────── │  REST + OAuth  │ ◄───────────── │  file   │
└────────────┘   JSON + Set-Cookie    └────────────────┘                └─────────┘
        │                                    │
        │  /oauth2/authorization/google      │
        └────────────────────────────────────┘
                     Google OAuth
```

**Flow**

1. Login screen → Continue with Google  
2. Backend creates/updates `app_users` with role  
3. Timetable page loads slots  
4. Click course → enrolled students API  

---

## 2. Database (short)

### Relevant ERD subset

```text
departments ──< employees >── faculty_courses >── courses
                                   │                  │
                                   │           course_schedule
                                   │                  │
 students ──< student_courses >────┘           specialisation_course
                                                      │
                                               specialisation

app_users (email, role, employee_id?)
```

### Why these tables

| Table | Why for 3.4 |
|-------|-------------|
| employees | Faculty identity |
| faculty_courses | Which courses faculty teaches |
| courses | Course code / name |
| course_schedule | Day, time, room, building |
| specialisation (+ link) | Specialization on timetable cell |
| students + student_courses | Roster after course click |
| app_users | OAuth email ↔ role ↔ employee |

Scripts: `database/create_academic_erp.sql`, `alter_…`, `insert_…`  
Runtime: H2 + JPA `ddl-auto=update` + `SeedData`.

---

## 3. Spring Boot section

### Package layout

```text
edu.iiitb.esd.academicerp
├── controller/     Auth, Faculty, Course
├── service/        FacultyTimetableService
├── repository/     Spring Data JPA
├── entity/         JPA tables
├── dto/            API request/response shapes
├── exception/      ApiExceptionHandler + domain errors
├── security/       OAuth user service + SecurityConfig
└── config/         SeedData
```

### Layering (one request)

```text
Controller  →  Service  →  Repository  →  Entity
    │              │
   DTO ◄───────────┘
    │
ExceptionHandler → ApiError JSON (no raw 500 for expected cases)
```

### Main DTOs

| DTO | Used for |
|-----|----------|
| AuthUserResponse | `/api/auth/me` |
| FacultyTimetableResponse + TimetableSlotResponse | timetable |
| CourseStudentsResponse + StudentSummaryResponse | roster |
| FacultySummaryResponse | admin faculty picker |
| ApiError | validation / 4xx body |

### APIs

| Method | Path | Who |
|--------|------|-----|
| GET | `/api/auth/me` | logged-in |
| GET | `/api/faculty/me/timetable` | USER (own) |
| GET | `/api/faculty/{id}/timetable` | ADMIN or self |
| GET | `/api/faculty` | ADMIN |
| GET | `/api/courses/{id}/students` | ADMIN or teaching faculty |

### RBAC

```text
Google email
    │
    ├─ in ADMIN_EMAILS? ──► role = ADMIN  (can pick any faculty)
    │
    └─ else ──► role = USER
                  └─ match employees.email ──► linked employee_id
                       └─ only own timetable / own course rosters
```

### Exception demos (viva)

| Case | Status |
|------|--------|
| Not logged in | 401 |
| Faculty opens another faculty timetable | 403 |
| Unknown course / faculty | 404 |
| Faculty with no courses | 200 + empty slots |

### Where to change for a new feature

- New field on API → entity + DTO + service mapping  
- New endpoint → controller method + service  
- New rule → service + maybe exception  
- New role check → `SecurityConfig` / `@PreAuthorize`

---

## 4. React section

### Frontend structure

```text
frontend/src
├── api/client.js        fetch + credentials + ApiError
├── auth/AuthContext.jsx session (/api/auth/me)
├── pages/
│   ├── LoginPage.jsx
│   └── TimetablePage.jsx
└── components/
    ├── TimetableGrid.jsx
    ├── StudentTable.jsx
    └── RoleBanner.jsx
```

### Screen → API map

```text
LoginPage
  └─ GET /oauth2/authorization/google   (proxied to backend)

TimetablePage (USER)
  ├─ GET /api/auth/me
  ├─ GET /api/faculty/me/timetable
  └─ click course → GET /api/courses/{id}/students

TimetablePage (ADMIN)
  ├─ GET /api/faculty
  ├─ GET /api/faculty/{id}/timetable
  └─ click course → GET /api/courses/{id}/students
```

### UI flow

```text
[Login] → Google → [/]
                │
                ├─ Role banner (Admin / Faculty)
                ├─ Admin only: faculty dropdown
                ├─ Timetable grid (day × time)
                │     chip shows code, name, room, specialization
                └─ Selected course panel → student table
```

### Tech notes

- Vite port **5173** (matches Google redirect URI)  
- Proxy `/api`, `/oauth2`, `/login/oauth2`, `/logout` → `:8080`  
- Session cookie via `credentials: 'include'`

### Where to change on frontend

- New API → `api/client.js` helper  
- New screen → `pages/` + route in `App.jsx`  
- Timetable cell UI → `TimetableGrid.jsx`  
- Auth behaviour → `AuthContext.jsx`

---

## 5. Run checklist (demo)

1. Fill `backend/.env` from `.env.example`  
2. `backend/run-local.ps1`  
3. `frontend` → `npm run dev`  
4. Login with Admin Google account → pick faculty → open course  
5. Login with Faculty Google account → only own timetable  
6. Show 403 by calling another faculty id as USER (optional Postman)

---

## 6. Deliverable map

| Deliverable | Where |
|-------------|--------|
| Software | `backend/` + `frontend/` |
| DB design scripts | `database/*.sql` (+ this doc’s DB section) |
| Viva explanation | this MD + PDF |
