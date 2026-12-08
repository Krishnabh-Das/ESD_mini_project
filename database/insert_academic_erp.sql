-- Sample data for Use Case 3.4 demos (mirrors backend SeedData).
-- Faculty emails must match Google accounts used as Normal User.

INSERT INTO departments (name, capacity) VALUES
('Computer Science', 40),
('Administration', 10);

INSERT INTO employees (first_name, last_name, email, title, department_id) VALUES
('Priya', 'Sharma', 'krishnabhdas6@gmail.com', 'Assistant Professor', 1),
('Arjun', 'Mehta',  'faculty2@example.com',    'Associate Professor', 1),
('Admin', 'User',   'krishnabhdas3@gmail.com', 'ERP Admin',           2);

INSERT INTO specialisation (code, name, description, academic_year, credits_required) VALUES
('TS', 'Theory & Systems', 'Core systems track', 2024, 20),
('DS', 'Data Science',     'ML and data track',  2024, 20);

INSERT INTO courses (course_code, name, description, academic_year, term, credits, capacity) VALUES
('CS601', 'Distributed Systems', 'Consistency and replication', 2024, 'Monsoon', 4, 40),
('CS602', 'Machine Learning',    'Supervised learning basics',  2024, 'Monsoon', 4, 40),
('CS603', 'Database Systems',    'Query processing and storage',2024, 'Monsoon', 4, 35),
('CS604', 'Computer Networks',   'Routing and transport',       2024, 'Monsoon', 3, 40);

INSERT INTO faculty_courses (faculty_id, course_id) VALUES
(1, 1), (1, 3),
(2, 2), (2, 4);

INSERT INTO course_schedule (course_id, time_slot, day_of_week, room, building) VALUES
(1, '09:00-10:30', 'Monday',    'R101', 'Academic Block'),
(1, '09:00-10:30', 'Wednesday', 'R101', 'Academic Block'),
(2, '11:00-12:30', 'Tuesday',   'R202', 'Academic Block'),
(2, '11:00-12:30', 'Thursday',  'R202', 'Academic Block'),
(3, '14:00-15:30', 'Monday',    'R105', 'Academic Block'),
(3, '14:00-15:30', 'Friday',    'R105', 'Academic Block'),
(4, '09:00-10:30', 'Tuesday',   'R110', 'Academic Block'),
(4, '09:00-10:30', 'Thursday',  'R110', 'Academic Block');

INSERT INTO specialisation_course (specialisation_id, course_id) VALUES
(1, 1), (1, 3), (1, 4),
(2, 2), (2, 3);

INSERT INTO students (roll_number, first_name, last_name, email, cgpa, total_credits, graduation_year) VALUES
('MT2026001', 'Asha',   'Rao',    'asha.rao@example.com',   3.6, 16, 2026),
('MT2026002', 'Vikram', 'Singh',  'vikram.s@example.com',   3.2, 16, 2026),
('MT2026003', 'Neha',   'Patel',  'neha.p@example.com',     3.8, 20, 2026),
('MT2026004', 'Rohan',  'Das',    'rohan.d@example.com',    3.1, 12, 2026),
('MT2026005', 'Isha',   'Nair',   'isha.n@example.com',     3.5, 16, 2026);

INSERT INTO student_courses (student_id, course_id, comments) VALUES
(1, 1, NULL), (2, 1, NULL), (3, 1, NULL), (5, 1, NULL),
(1, 2, NULL), (3, 2, NULL), (4, 2, NULL),
(2, 3, NULL), (3, 3, NULL), (4, 3, NULL), (5, 3, NULL),
(1, 4, NULL), (2, 4, NULL), (5, 4, NULL);

INSERT INTO app_users (email, role, display_name, employee_id) VALUES
('krishnabhdas3@gmail.com', 'ADMIN', 'Admin User',   3),
('krishnabhdas6@gmail.com', 'USER',  'Priya Sharma', 1),
('faculty2@example.com',    'USER',  'Arjun Mehta',  2);
