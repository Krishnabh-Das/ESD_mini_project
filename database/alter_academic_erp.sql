-- Incremental alterations for Use Case 3.4 (kept for Deliverable #2 style).
-- Base schema lives in create_academic_erp.sql.

-- Useful lookup indexes for timetable + roster queries
CREATE INDEX IF NOT EXISTS idx_faculty_courses_faculty ON faculty_courses (faculty_id);
CREATE INDEX IF NOT EXISTS idx_faculty_courses_course  ON faculty_courses (course_id);
CREATE INDEX IF NOT EXISTS idx_course_schedule_course  ON course_schedule (course_id);
CREATE INDEX IF NOT EXISTS idx_student_courses_course  ON student_courses (course_id);
CREATE INDEX IF NOT EXISTS idx_employees_email         ON employees (email);
CREATE INDEX IF NOT EXISTS idx_app_users_email         ON app_users (email);
