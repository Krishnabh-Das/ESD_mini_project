# Mini Project Report

**Course:** CSE513B — Enterprise Software Development  
**Institute:** International Institute of Information Technology Bangalore  
**Student:** Krishnabh Das  
**Roll No.:** MT2026045  
**Use Case:** 3.4 — Faculty Display Timetable  
**GitHub Repository:** https://github.com/Krishnabh-Das/ESD_mini_project  

**Technology stack:** Spring Boot 3.3 · Java 17 · React (Vite) · H2 · Google OAuth 2.0 / OIDC · RBAC  

**Submission:** this project report PDF together with the GitHub link. Database design is in the same report. The source code is in the GitHub repository.

---

## 1. Introduction and problem statement

**Use Case 3.4.** Ask the faculty to login and then display his timetable for all the courses (including specialization and room number) he teaches. If a faculty selects a particular course, then display all the students enrolled for that course.

This mini-project implements that use case as a full-stack Academic ERP slice with Google OAuth and Admin / Normal User RBAC, validation, and exception handling beyond the happy path.

### Demo Google accounts

| Email | Role | Capabilities |
|-------|------|--------------|
| `krishnabhdas3@gmail.com` | ADMIN | Faculty picker, any timetable, any course roster |
| `krishnabhdas6@gmail.com` | USER (faculty) | Priya Sharma — own timetable and own course students |
| `jalehump56@gmail.com` | USER (faculty) | Arjun Mehta — own timetable and own course students |

Any other Google account (including a student email) is rejected at OAuth login.

### Features and modules

- **Auth module:** Google OIDC login, session cookie, role resolution, logout
- **Faculty timetable module:** weekly slots with specialisation and room
- **Course roster module:** enrolled students for a selected course
- **Admin oversight:** list faculty and inspect any faculty timetable
- **API + exception layer:** DTO contracts and consistent 4xx `ApiError` responses

---

## 2. Database design (Deliverable #2)

Only the classes needed for timetable display, enrolled-student listing, and Google OAuth RBAC are included. Conceptual design is the UML class diagram. Logical design is the object-relational mapping. Implementation design is create / alter / insert SQL (Appendix A and `database/`).

---

## 3. Software design

### OAuth login flow

Browser → `/oauth2/authorization/google` → Google consent → `/login/oauth2/code/google` → `CustomOidcUserService`:

1. Require verified email
2. If email in `ADMIN_EMAILS` → ADMIN
3. Else if email matches `employees.email` → USER linked to that faculty
4. Else → reject (`unauthorized_user`) and redirect to login with `error=unauthorized`

### API abstraction

`Controller` (HTTP + `@PreAuthorize`) → `Service` (RBAC rules + domain) → `Repository` (JPA) → `Entity` → response `DTO`. The React client uses `api/client.js` (`apiFetch` with credentials) so pages never call fetch ad hoc.

### API contracts

| Method | Path | Roles | Purpose |
|--------|------|-------|---------|
| GET | `/api/auth/me` | ADMIN, USER | Current user and role |
| GET | `/api/faculty` | ADMIN | Faculty list for picker |
| GET | `/api/faculty/me/timetable` | linked USER | Own timetable slots |
| GET | `/api/faculty/{id}/timetable` | ADMIN or self | Faculty timetable |
| GET | `/api/courses/{id}/students` | ADMIN or teacher | Enrolled students |

### Exception handling

`ApiExceptionHandler` maps expected failures to `ApiError` JSON so they do not become unhandled 500s: 401 unauthenticated, 403 forbidden RBAC, 404 missing resource/route, 400 invalid id, 405 wrong method.

---

## 4. Demonstration screenshots

See the PDF figures for login, unauthorized login, Admin timetable, Faculty timetable, student roster, and sample API success/error JSON.

---

## 5. Technologies and repository

Spring Boot 3.3, Java 17, Spring Security OAuth2/OIDC, Spring Data JPA, H2, React (Vite), Google OAuth.

GitHub: https://github.com/Krishnabh-Das/ESD_mini_project
