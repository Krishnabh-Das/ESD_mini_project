# Mini Project Report

**Course:** CSE513B — Enterprise Software Development  
**Institute:** International Institute of Information Technology Bangalore  
**Student:** Krishnabh Das  
**Roll No.:** MT2026045  
**Use Case:** 3.4 — Faculty Display Timetable  
**GitHub Repository:** https://github.com/Krishnabh-Das/ESD_mini_project  

**Technology stack:** Spring Boot 3.3 · Java 17 · React (Vite) · H2 · Google OAuth 2.0 / OIDC · RBAC  

---

## Table of contents

1. Introduction  
2. Objectives and scope  
3. System architecture  
4. Database design (Deliverable #2)  
5. API design  
6. Backend design  
7. Frontend design  
8. Authentication and RBAC  
9. Exception handling and validation  
10. Testing and demonstration  
11. Conclusion and references  

---

## 1. Introduction

This mini project implements **Use Case 3.4 — Faculty Display Timetable** from the Academic ERP problem statement.

### 1.1 Problem statement

> Ask the faculty to login and then display his timetable for all the courses (including specialization and room number) he teaches. If a faculty selects a particular course, then display all the students enrolled for that course.

### 1.2 Course deliverables addressed

| Deliverable | How this project satisfies it |
|-------------|-------------------------------|
| #1 Software (40%) | React frontend + Spring Boot backend + Google OAuth RBAC in GitHub |
| #2 Database design (20%) | Conceptual ER, OR mapping, `create` / `alter` / `insert` SQL scripts |
| #3 Individual demo / viva (40%) | Normal flow, exception flow, Admin vs Faculty login, change points |

**Submission:** this Project Report PDF **with** the GitHub link above.

---

## 2. Objectives and scope

### 2.1 Objectives

1. Allow faculty (Normal User) to sign in with Google and view their own teaching timetable.  
2. Show **day, time, room, building, course code/name, specialization** on each slot.  
3. On selecting a course, list **enrolled students**.  
4. Allow **Admin** to pick any faculty and view the same information (RBAC).  
5. Handle expected errors with proper HTTP status codes (not HTTP 500).  

### 2.2 Scope (in)

- Academic ERP ERD **subset** required for 3.4 only.  
- Google OAuth (OIDC) with roles `ADMIN` and `USER`.  
- H2 persistence for local demo; SQL scripts for implementation design.  

### 2.3 Scope (out)

- Course creation/update, grade entry, fee payment, hostel, placement, salary modules.  
- Full production MySQL deployment (scripts are MySQL-style; runtime demo uses H2).  

---

## 3. System architecture

```text
┌──────────────┐   HTTP + session cookie    ┌────────────────────┐    JPA     ┌─────────┐
│  Browser     │ ◄────────────────────────► │  Spring Boot       │ ◄────────► │  H2 DB  │
│  React Vite  │   (proxied /api, /oauth2)  │  REST + Security    │            │  file   │
│  :5173       │                            │  :8080             │            └─────────┘
└──────────────┘                            └────────────────────┘
        │                                            │
        │         Google OIDC authorization          │
        └──────────────────► accounts.google.com ◄───┘
```

### 3.1 High-level flow

1. User opens `http://localhost:5173` → Login page.  
2. **Continue with Google** → `/oauth2/authorization/google` (proxied to backend).  
3. Google redirects to `http://localhost:5173/login/oauth2/code/google`.  
4. Backend creates/updates `app_users`, sets session, redirects to `/`.  
5. Frontend calls `GET /api/auth/me`, then loads timetable APIs.  
6. User clicks a course cell → `GET /api/courses/{id}/students`.  

### 3.2 Repository layout

```text
ESD_mini_project/
├── backend/      Spring Boot (edu.iiitb.esd.academicerp)
├── frontend/     React + Vite
├── database/     create_academic_erp.sql, alter_…, insert_…
└── docs/         Project report + viva notes
```

---

## 4. Database design (Deliverable #2)

Reference: Academic ERP ERD (only tables needed for Faculty Timetable).

### 4.1 Conceptual design — class / ER diagram

**Entities and relationships**

```text
Department ──< Employee >──< FacultyCourse >── Course
                                  │                 │
                                  │          CourseSchedule
                                  │                 │
Student ──< StudentCourse >───────┘          SpecialisationCourse
                                                    │
                                             Specialisation

AppUser (email, role) ── optional link ──> Employee
```

**Cardinality**

| Relationship | Cardinality | Meaning |
|--------------|-------------|---------|
| Department–Employee | 1 : N | Faculty belongs to a department |
| Employee–Course (FacultyCourse) | M : N | Faculty teaches many courses |
| Course–CourseSchedule | 1 : N | A course has multiple slots |
| Course–Specialisation | M : N | Course mapped to specialization(s) |
| Student–Course (StudentCourse) | M : N | Enrollment |
| AppUser–Employee | 0..1 : 0..1 | OAuth identity may link to faculty |

### 4.2 Entity attributes (conceptual)

| Entity | Attributes |
|--------|------------|
| **Department** | departmentId (PK), name, capacity |
| **Employee** | employeeId (PK), firstName, lastName, email, title, photographPath, departmentId (FK) |
| **Course** | courseId (PK), courseCode, name, description, academicYear, term, credits, capacity |
| **FacultyCourse** | id (PK), facultyId (FK), courseId (FK) |
| **CourseSchedule** | id (PK), courseId (FK), timeSlot, dayOfWeek, room, building |
| **Specialisation** | specialisationId (PK), code, name, description, academicYear, creditsRequired |
| **SpecialisationCourse** | id (PK), specialisationId (FK), courseId (FK) |
| **Student** | studentId (PK), rollNumber, firstName, lastName, email, photographPath, cgpa, totalCredits, graduationYear |
| **StudentCourse** | id (PK), studentId (FK), courseId (FK), comments |
| **AppUser** | id (PK), email, role, displayName, employeeId (FK, nullable) |

### 4.3 Logical design — object–relational mapping

| Class | Table | Primary key | Important columns / constraints |
|-------|-------|-------------|----------------------------------|
| Department | `departments` | `department_id` | `name`, `capacity` |
| Employee | `employees` | `employee_id` | `email` UNIQUE, FK `department_id` |
| Course | `courses` | `course_id` | `course_code` UNIQUE, credits, capacity |
| FacultyCourse | `faculty_courses` | `id` | UNIQUE(`faculty_id`,`course_id`), FKs |
| CourseSchedule | `course_schedule` | `id` | FK `course_id`, `day_of_week`, `time_slot`, `room`, `building` |
| Specialisation | `specialisation` | `specialisation_id` | `code` UNIQUE |
| SpecialisationCourse | `specialisation_course` | `id` | UNIQUE(spec, course), FKs |
| Student | `students` | `student_id` | `roll_number` UNIQUE, `cgpa` |
| StudentCourse | `student_courses` | `id` | UNIQUE(student, course), FKs |
| AppUser | `app_users` | `id` | `email` UNIQUE, `role`, FK `employee_id` |

**Naming note:** H2 reserves `DAY`, `TIME`, `YEAR` — mapped as `day_of_week`, `time_slot`, `academic_year`.

### 4.4 Implementation design — SQL scripts

| Script | Role |
|--------|------|
| `database/create_academic_erp.sql` | CREATE TABLE with PKs, FKs, UNIQUEs |
| `database/alter_academic_erp.sql` | Indexes on faculty_id, course_id, email |
| `database/insert_academic_erp.sql` | Seed faculty, courses, schedules, students |

**Excerpt — `course_schedule`**

```sql
CREATE TABLE IF NOT EXISTS course_schedule (
    id          BIGINT AUTO_INCREMENT PRIMARY KEY,
    course_id   BIGINT      NOT NULL,
    time_slot   VARCHAR(20) NOT NULL,
    day_of_week VARCHAR(20) NOT NULL,
    room        VARCHAR(30),
    building    VARCHAR(50),
    CONSTRAINT fk_schedule_course FOREIGN KEY (course_id) REFERENCES courses (course_id)
);
```

**Runtime:** H2 file DB + JPA `ddl-auto=update` + `SeedData` (same logical content as insert script).

### 4.5 Schema diagram (tables with PK / FK)

See PDF figure: each table drawn as a box with column list (`PK` / `FK` prefixes) and relationship arrows matching the FKs above.

---

## 5. API design

Base URL (via Vite proxy): `http://localhost:5173` → backend `http://localhost:8080`.  
All `/api/**` require an authenticated session cookie except that unauthenticated calls return **401**.

### 5.1 API catalogue

| # | Method | Path | Roles | Purpose |
|---|--------|------|-------|---------|
| 1 | GET | `/api/auth/me` | ADMIN, USER | Current user profile + role |
| 2 | GET | `/api/faculty` | ADMIN | List faculty for dropdown |
| 3 | GET | `/api/faculty/me/timetable` | USER (faculty) | Own timetable slots |
| 4 | GET | `/api/faculty/{employeeId}/timetable` | ADMIN or self | Timetable for one faculty |
| 5 | GET | `/api/courses/{courseId}/students` | ADMIN or teaching faculty | Enrolled students |

### 5.2 Endpoint details

#### 5.2.1 `GET /api/auth/me`

**Auth:** logged in  
**Sample response**

```json
{
  "email": "krishnabhdas3@gmail.com",
  "displayName": "Krishnabh Das",
  "role": "ADMIN",
  "employeeId": null,
  "employeeName": "Krishnabh Das"
}
```

#### 5.2.2 `GET /api/faculty`

**Auth:** ADMIN only  
**Sample response**

```json
[
  {
    "employeeId": 1,
    "firstName": "Priya",
    "lastName": "Sharma",
    "email": "faculty1@example.com",
    "title": "Assistant Professor",
    "departmentName": "Computer Science"
  }
]
```

#### 5.2.3 `GET /api/faculty/me/timetable`  
#### 5.2.4 `GET /api/faculty/{employeeId}/timetable`

**Auth:** USER for `/me`; ADMIN (or matching self) for `/{id}`  
**Sample response**

```json
{
  "employeeId": 1,
  "facultyName": "Priya Sharma",
  "email": "faculty1@example.com",
  "slots": [
    {
      "scheduleId": 1,
      "courseId": 1,
      "courseCode": "CS601",
      "courseName": "Distributed Systems",
      "credits": 4,
      "day": "Monday",
      "time": "09:00-10:30",
      "room": "R101",
      "building": "Academic Block",
      "specialisationCode": "TS",
      "specialisationName": "Theory & Systems"
    }
  ]
}
```

#### 5.2.5 `GET /api/courses/{courseId}/students`

**Auth:** ADMIN, or USER who teaches that course  
**Sample response**

```json
{
  "courseId": 1,
  "courseCode": "CS601",
  "courseName": "Distributed Systems",
  "capacity": 40,
  "students": [
    {
      "studentId": 1,
      "rollNumber": "MT2026001",
      "firstName": "Asha",
      "lastName": "Rao",
      "email": "asha.rao@example.com",
      "cgpa": 3.6
    }
  ]
}
```

### 5.3 Auth-related HTTP paths (not under `/api`)

| Path | Purpose |
|------|---------|
| `/oauth2/authorization/google` | Start Google login |
| `/login/oauth2/code/google` | OAuth callback |
| `POST /logout` | End session |

---

## 6. Backend design

### 6.1 Package structure

```text
edu.iiitb.esd.academicerp
├── controller/     AuthController, FacultyController, CourseController
├── service/        FacultyTimetableService
├── repository/     Spring Data JPA repositories
├── entity/         JPA entities + Role enum
├── dto/            API response models
├── exception/      Domain exceptions + ApiExceptionHandler
├── security/       SecurityConfig, CustomOidcUserService, AppUserPrincipal
└── config/         SeedData
```

### 6.2 Layering

```text
HTTP request
   → Controller (maps path / status)
   → Service (business rules, RBAC checks)
   → Repository (queries)
   → Entity
   ← DTO returned to client
```

### 6.3 Key DTOs

| DTO | Used by |
|-----|---------|
| `AuthUserResponse` | `/api/auth/me` |
| `FacultySummaryResponse` | `/api/faculty` |
| `FacultyTimetableResponse` + `TimetableSlotResponse` | timetable endpoints |
| `CourseStudentsResponse` + `StudentSummaryResponse` | roster endpoint |
| `ApiError` | validation / 4xx bodies |

### 6.4 Timetable query logic (service)

1. Resolve faculty `employeeId` (self or path id with permission check).  
2. Load `faculty_courses` → course ids.  
3. Load `course_schedule` for those courses.  
4. Attach specialization via `specialisation_course`.  
5. Sort by day order then time; return DTO slots.  

---

## 7. Frontend design

### 7.1 Structure

```text
frontend/src
├── api/client.js           fetch + credentials + ApiError
├── auth/AuthContext.jsx    session via /api/auth/me
├── pages/LoginPage.jsx
├── pages/TimetablePage.jsx
└── components/
    ├── TimetableGrid.jsx
    ├── StudentTable.jsx
    └── RoleBanner.jsx
```

### 7.2 Screens

| Screen | Behaviour |
|--------|-----------|
| Login | Continue with Google |
| Timetable (USER) | Own grid; click cell → students |
| Timetable (ADMIN) | Faculty dropdown → grid → students |

### 7.3 Screen → API map

```text
LoginPage  →  /oauth2/authorization/google
TimetablePage (USER)
   → GET /api/auth/me
   → GET /api/faculty/me/timetable
   → GET /api/courses/{id}/students
TimetablePage (ADMIN)
   → GET /api/faculty
   → GET /api/faculty/{id}/timetable
   → GET /api/courses/{id}/students
```

Vite proxies `/api`, `/oauth2`, `/login`, `/logout` to port 8080 with `changeOrigin: false` so the session cookie works.

---

## 8. Authentication and RBAC

### 8.1 Google OIDC

- Scopes: `openid`, `profile`, `email`  
- Redirect URI: `http://localhost:5173/login/oauth2/code/google`  
- `CustomOidcUserService` loads verified email, upserts `app_users`, returns `AppUserPrincipal`

### 8.2 Role assignment

| Condition | Role |
|-----------|------|
| Email in `ADMIN_EMAILS` (.env) | `ADMIN` |
| Otherwise | `USER` (Normal User / Faculty) |
| Faculty linkage | `employees.email` match → `employee_id` on `app_users` |

### 8.3 Authorization rules

| Action | ADMIN | USER (faculty) |
|--------|-------|----------------|
| List all faculty | Yes | No (403) |
| Own timetable | Yes (via picker / if linked) | Yes |
| Another faculty timetable | Yes | No (403) |
| Students of own course | Yes | Yes |
| Students of course not taught | Yes | No (403) |

---

## 9. Exception handling and validation

Global `@RestControllerAdvice` (`ApiExceptionHandler`) returns `ApiError` JSON.

| Situation | Status | Notes |
|-----------|--------|-------|
| Not authenticated | 401 | Login required |
| Faculty accesses another faculty id | 403 | ForbiddenOperationException |
| Course/faculty missing | 404 | ResourceNotFoundException |
| Validation / bad argument | 400 | fieldErrors when applicable |
| Unexpected failure | 500 | Generic message only |

Expected business errors **do not** surface as unhandled 500s.

---

## 10. Testing and demonstration

### 10.1 Normal flow (Admin)

1. Login with Admin Google account.  
2. Select faculty from dropdown.  
3. Verify slots show specialization + room.  
4. Click a course → enrolled students table.  

### 10.2 Normal flow (Faculty / Normal User)

1. Login with faculty Google email matching seeded `employees.email`.  
2. See only own timetable.  
3. Open a taught course → roster.  

### 10.3 Exception flow

1. Call `/api/faculty/me/timetable` without login → 401.  
2. As USER, call `/api/faculty/{otherId}/timetable` → 403.  
3. Unknown course id → 404.  

### 10.4 How to run

```powershell
cd backend
Copy-Item .env.example .env   # set GOOGLE_CLIENT_ID/SECRET, ADMIN_EMAILS
.\run-local.ps1

cd ..\frontend
npm install
npm run dev
```

Open http://localhost:5173  

---

## 11. Conclusion

This project delivers Use Case **3.4 Faculty Display Timetable** with:

- Layered Spring Boot backend and React frontend  
- Google OAuth / OIDC with Admin and Normal User RBAC  
- Database design (conceptual, logical OR mapping, SQL scripts) for the Academic ERP subset  
- Documented REST APIs and exception behaviour suitable for viva demonstration  

**GitHub (submit with this report):** https://github.com/Krishnabh-Das/ESD_mini_project  

### References

1. Academic ERP Project Use Cases (course handout) — Use Case 3.4  
2. CSE513B ESD Project Deliverables  
3. Academic ERP ERD (schema reference)  
4. Spring Security OAuth2 Client / OIDC documentation  
5. Project repository: https://github.com/Krishnabh-Das/ESD_mini_project  
