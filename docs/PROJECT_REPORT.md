# CSE513B Enterprise Software Development — Mini Project Report

| Field | Value |
|-------|--------|
| **Student** | Krishnabh Das |
| **Roll No.** | MT2026045 |
| **Use Case** | 3.4 Faculty Display Timetable |
| **GitHub** | https://github.com/Krishnabh-Das/ESD_mini_project |
| **Stack** | Spring Boot 3.3 · React (Vite) · H2 · Google OAuth + RBAC |

> **Submission note:** Software lives in the GitHub repository above. This report covers Deliverable #2 (Database Design) and enough architecture to support the viva (Deliverable #3).

---

## 1. Problem statement (Use Case 3.4)

Ask the faculty to login and display the timetable for all courses they teach (including **specialization** and **room number**). If a faculty selects a particular course, display all students enrolled for that course.

Mandatory course requirements also applied:

- Google OAuth with **Admin** and **Normal User** roles
- Validation and exception handling (no raw 500 for expected errors)
- Database design for only the ERD subset needed for this use case

---

## 2. GitHub repository (Deliverable #1 — Software)

**Link:** https://github.com/Krishnabh-Das/ESD_mini_project

```text
ESD_mini_project/
├── backend/     Spring Boot API + Google OIDC login + RBAC
├── frontend/    React (Vite) UI — login, timetable, roster
├── database/    create_academic_erp.sql, alter_…, insert_…
└── docs/        This project report (+ viva notes)
```

### Roles

| Role | Meaning in this project | Capability |
|------|-------------------------|------------|
| ADMIN | Admin Google email in `ADMIN_EMAILS` | Pick any faculty; view timetable + roster |
| USER | Faculty Google email linked to `employees` | Own timetable; own course rosters only |

### Main APIs

| Method | Path | Who |
|--------|------|-----|
| GET | `/api/auth/me` | Logged-in |
| GET | `/api/faculty/me/timetable` | Faculty (USER) |
| GET | `/api/faculty/{id}/timetable` | ADMIN or self |
| GET | `/api/faculty` | ADMIN |
| GET | `/api/courses/{id}/students` | ADMIN or teaching faculty |

---

## 3. Deliverable #2 — Database Design

Reference: Academic ERP ERD (subset for 3.4 only).

### 3.1 Conceptual design (class diagram)

Relevant classes / associations:

```text
Department 1──* Employee
Employee *──* Course          (via FacultyCourse)
Course 1──* CourseSchedule
Course *──* Specialisation    (via SpecialisationCourse)
Student *──* Course           (via StudentCourse)
AppUser 0..1──0..1 Employee   (OAuth identity ↔ faculty)
```

Entities kept for 3.4:

- **Employee** — faculty who teaches
- **Course** — taught course
- **FacultyCourse** — teaching assignment
- **CourseSchedule** — day, time, room, building
- **Specialisation** / **SpecialisationCourse** — specialization label on timetable
- **Student** / **StudentCourse** — enrollment roster
- **Department** — employee belonging
- **AppUser** — Google email, role, optional employee link

### 3.2 Logical design (OR mapping)

| Class | Table | PK | Notable columns / FKs |
|-------|-------|----|------------------------|
| Department | departments | department_id | name, capacity |
| Employee | employees | employee_id | email UNIQUE, FK department_id |
| Course | courses | course_id | course_code UNIQUE, credits, capacity |
| FacultyCourse | faculty_courses | id | FK faculty_id, FK course_id, UNIQUE(pair) |
| CourseSchedule | course_schedule | id | FK course_id, day_of_week, time_slot, room, building |
| Specialisation | specialisation | specialisation_id | code UNIQUE |
| SpecialisationCourse | specialisation_course | id | FK specialisation_id, FK course_id |
| Student | students | student_id | roll_number UNIQUE, cgpa |
| StudentCourse | student_courses | id | FK student_id, FK course_id |
| AppUser | app_users | id | email UNIQUE, role, FK employee_id |

Reserved-word columns mapped safely for H2/MySQL: `day_of_week`, `time_slot`, `academic_year`.

### 3.3 Implementation design (SQL scripts)

As per class practice, scripts are in `database/`:

| Script | Purpose |
|--------|---------|
| [`create_academic_erp.sql`](../database/create_academic_erp.sql) | CREATE TABLE + PKs/FKs/UNIQUEs |
| [`alter_academic_erp.sql`](../database/alter_academic_erp.sql) | Indexes for timetable/roster lookups |
| [`insert_academic_erp.sql`](../database/insert_academic_erp.sql) | Demo faculty, courses, schedules, students |

Runtime uses **H2 file DB** with JPA `ddl-auto=update` and `SeedData` for local demo (same content as insert script).

---

## 4. Backend design (for viva)

Package: `edu.iiitb.esd.academicerp`

```text
controller → service → repository → entity
                 ↓
               dto
exception/ApiExceptionHandler → ApiError JSON
security/CustomOidcUserService + SecurityConfig
```

**Request path for timetable:**  
`FacultyController` → `FacultyTimetableService` → join `faculty_courses` + `course_schedule` + specialization → `FacultyTimetableResponse` / slots.

**Google OAuth:** OIDC user service maps verified email → `ADMIN` (allowlist) or `USER` (faculty). Session cookie used by React via Vite proxy.

### Exception flows (demo)

| Case | HTTP |
|------|------|
| Not logged in | 401 |
| Faculty views another faculty’s timetable | 403 |
| Unknown course / faculty | 404 |
| Faculty with no courses | 200 + empty slots |

### Where to change for a new feature

- New API field → entity + DTO + service mapping  
- New endpoint → controller + service  
- New business rule → service (+ exception)  
- New auth rule → `SecurityConfig` / `@PreAuthorize`

---

## 5. Frontend design (for viva)

```text
LoginPage → Google OAuth
TimetablePage → grid (day × time) → click course → StudentTable
Admin → faculty dropdown first
```

Tech: Vite on **5173**, proxy `/api` and OAuth paths to Spring **8080**, `credentials: 'include'`.

Screens call:

- USER: `/api/faculty/me/timetable` then `/api/courses/{id}/students`
- ADMIN: `/api/faculty` + `/api/faculty/{id}/timetable` then students API

---

## 6. Demo checklist (Deliverable #3)

1. Admin Google login → pick faculty → see specialization + room → open course roster  
2. Faculty Google login → only own timetable  
3. Exception: unauthenticated API → 401; faculty accessing another id → 403  
4. Explain change points (section 4–5)

---

## 7. How to run

```powershell
# backend
cd backend
Copy-Item .env.example .env   # fill Google client id/secret + ADMIN_EMAILS
.\run-local.ps1

# frontend
cd frontend
npm install
npm run dev
```

Open http://localhost:5173  

Redirect URI in GCP: `http://localhost:5173/login/oauth2/code/google`
