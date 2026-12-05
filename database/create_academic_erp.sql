-- Academic ERP subset for Use Case 3.4 (Faculty Display Timetable)
-- MySQL-style DDL (logical design). Runtime app uses H2 with JPA ddl-auto=update.

CREATE TABLE IF NOT EXISTS departments (
    department_id   BIGINT AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(100) NOT NULL,
    capacity        INT
);

CREATE TABLE IF NOT EXISTS employees (
    employee_id     BIGINT AUTO_INCREMENT PRIMARY KEY,
    first_name      VARCHAR(50)  NOT NULL,
    last_name       VARCHAR(50)  NOT NULL,
    email           VARCHAR(120) NOT NULL UNIQUE,
    title           VARCHAR(80),
    photograph_path VARCHAR(255),
    department_id   BIGINT,
    CONSTRAINT fk_employee_department
        FOREIGN KEY (department_id) REFERENCES departments (department_id)
);

CREATE TABLE IF NOT EXISTS specialisation (
    specialisation_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    code              VARCHAR(20)  NOT NULL UNIQUE,
    name              VARCHAR(100) NOT NULL,
    description       VARCHAR(500),
    academic_year     INT,
    credits_required  INT
);

CREATE TABLE IF NOT EXISTS courses (
    course_id      BIGINT AUTO_INCREMENT PRIMARY KEY,
    course_code    VARCHAR(20)  NOT NULL UNIQUE,
    name           VARCHAR(120) NOT NULL,
    description    VARCHAR(1000),
    academic_year  INT,
    term           VARCHAR(20),
    credits        INT,
    capacity       INT
);

CREATE TABLE IF NOT EXISTS students (
    student_id      BIGINT AUTO_INCREMENT PRIMARY KEY,
    roll_number     VARCHAR(20)  NOT NULL UNIQUE,
    first_name      VARCHAR(50)  NOT NULL,
    last_name       VARCHAR(50)  NOT NULL,
    email           VARCHAR(120) NOT NULL UNIQUE,
    photograph_path VARCHAR(255),
    cgpa            DOUBLE,
    total_credits   INT,
    graduation_year INT
);

CREATE TABLE IF NOT EXISTS faculty_courses (
    id         BIGINT AUTO_INCREMENT PRIMARY KEY,
    faculty_id BIGINT NOT NULL,
    course_id  BIGINT NOT NULL,
    CONSTRAINT uq_faculty_course UNIQUE (faculty_id, course_id),
    CONSTRAINT fk_fc_faculty FOREIGN KEY (faculty_id) REFERENCES employees (employee_id),
    CONSTRAINT fk_fc_course  FOREIGN KEY (course_id)  REFERENCES courses (course_id)
);

CREATE TABLE IF NOT EXISTS course_schedule (
    id          BIGINT AUTO_INCREMENT PRIMARY KEY,
    course_id   BIGINT      NOT NULL,
    time_slot   VARCHAR(20) NOT NULL,
    day_of_week VARCHAR(20) NOT NULL,
    room        VARCHAR(30),
    building    VARCHAR(50),
    CONSTRAINT fk_schedule_course FOREIGN KEY (course_id) REFERENCES courses (course_id)
);

CREATE TABLE IF NOT EXISTS specialisation_course (
    id                BIGINT AUTO_INCREMENT PRIMARY KEY,
    specialisation_id BIGINT NOT NULL,
    course_id         BIGINT NOT NULL,
    CONSTRAINT uq_spec_course UNIQUE (specialisation_id, course_id),
    CONSTRAINT fk_sc_spec   FOREIGN KEY (specialisation_id) REFERENCES specialisation (specialisation_id),
    CONSTRAINT fk_sc_course FOREIGN KEY (course_id)         REFERENCES courses (course_id)
);

CREATE TABLE IF NOT EXISTS student_courses (
    id         BIGINT AUTO_INCREMENT PRIMARY KEY,
    student_id BIGINT NOT NULL,
    course_id  BIGINT NOT NULL,
    comments   VARCHAR(500),
    CONSTRAINT uq_student_course UNIQUE (student_id, course_id),
    CONSTRAINT fk_stc_student FOREIGN KEY (student_id) REFERENCES students (student_id),
    CONSTRAINT fk_stc_course  FOREIGN KEY (course_id)  REFERENCES courses (course_id)
);

CREATE TABLE IF NOT EXISTS app_users (
    id           BIGINT AUTO_INCREMENT PRIMARY KEY,
    email        VARCHAR(120) NOT NULL UNIQUE,
    role         VARCHAR(20)  NOT NULL,
    display_name VARCHAR(120),
    employee_id  BIGINT,
    CONSTRAINT fk_user_employee FOREIGN KEY (employee_id) REFERENCES employees (employee_id)
);
