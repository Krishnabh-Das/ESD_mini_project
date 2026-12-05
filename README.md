# Academic ERP — Faculty Display Timetable (Use Case 3.4)

**Roll:** MT2026045  
**Course:** CSE513B Enterprise Software Development

Faculty logs in with Google, sees the timetable for courses they teach (specialization + room), and can open a course to view enrolled students.

## Structure

```
backend/     Spring Boot API (Java 17, JPA, H2, Google OAuth + RBAC)
frontend/    React (Vite) web UI
database/    create / alter / insert SQL scripts
docs/        Viva notes (MD source + generated PDF)
```

## Roles

| Role  | Who              | What they can do                                      |
|-------|------------------|--------------------------------------------------------|
| ADMIN | Admin email      | Pick any faculty, view their timetable and rosters     |
| USER  | Faculty email    | View own timetable and enrolled students of own courses|

## Quick start

Details will be filled as the app is wired up. You will need:

1. Java 17+ and Node.js 20+
2. A Google OAuth web client (redirect URI `http://localhost:5173/login/oauth2/code/google`)
3. Copy `backend/.env.example` → `backend/.env` and set client id/secret + admin emails
