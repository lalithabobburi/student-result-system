-- =====================================================================
-- Student Result Management System - Database Schema & Sample Data
-- Engine: MySQL 8.0+
-- =====================================================================

CREATE DATABASE IF NOT EXISTS student_result_db
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE student_result_db;

-- ---------------------------------------------------------------------
-- Table: users  (login credentials)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'student',
    is_active_account BOOLEAN NOT NULL DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Table: students  (profile data, 1:1 with users)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    roll_number VARCHAR(30) NOT NULL UNIQUE,
    full_name VARCHAR(120) NOT NULL,
    department VARCHAR(80) NOT NULL,
    batch_year INT NOT NULL,
    phone VARCHAR(15),
    address VARCHAR(255),
    profile_image VARCHAR(255) DEFAULT 'default.png',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_students_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Table: semesters
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS semesters (
    id INT AUTO_INCREMENT PRIMARY KEY,
    semester_number INT NOT NULL UNIQUE,
    semester_name VARCHAR(50) NOT NULL
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Table: subjects
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS subjects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    semester_id INT NOT NULL,
    subject_code VARCHAR(20) NOT NULL UNIQUE,
    subject_name VARCHAR(120) NOT NULL,
    credits INT NOT NULL DEFAULT 3,
    CONSTRAINT fk_subjects_semester FOREIGN KEY (semester_id) REFERENCES semesters(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Table: results
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    semester_id INT NOT NULL,
    subject_id INT NOT NULL,
    grade VARCHAR(5) NOT NULL,
    grade_point DECIMAL(3,2) NOT NULL,
    exam_date DATE,
    CONSTRAINT fk_results_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    CONSTRAINT fk_results_semester FOREIGN KEY (semester_id) REFERENCES semesters(id) ON DELETE CASCADE,
    CONSTRAINT fk_results_subject FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Table: login_logs  (audit trail, feeds Prometheus metrics)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS login_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    username_attempted VARCHAR(50),
    ip_address VARCHAR(45),
    status VARCHAR(20) NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_loginlogs_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- =====================================================================
-- Sample Data
-- =====================================================================

-- ---- Semesters ----
INSERT INTO semesters (semester_number, semester_name) VALUES
(1, 'Semester 1'), (2, 'Semester 2'), (3, 'Semester 3'), (4, 'Semester 4')
ON DUPLICATE KEY UPDATE semester_name = VALUES(semester_name);

-- ---- Subjects ----
INSERT INTO subjects (semester_id, subject_code, subject_name, credits) VALUES
(1, 'CS101', 'Programming Fundamentals', 4),
(1, 'MA101', 'Engineering Mathematics I', 4),
(1, 'PH101', 'Engineering Physics', 3),
(2, 'CS102', 'Data Structures', 4),
(2, 'MA102', 'Engineering Mathematics II', 4),
(2, 'EE101', 'Basic Electrical Engineering', 3),
(3, 'CS201', 'Database Management Systems', 4),
(3, 'CS202', 'Operating Systems', 4),
(3, 'CS203', 'Object Oriented Programming', 3),
(4, 'CS204', 'Computer Networks', 4),
(4, 'CS205', 'Software Engineering', 3),
(4, 'CS206', 'Web Technologies', 3)
ON DUPLICATE KEY UPDATE subject_name = VALUES(subject_name);

-- ---- Users ----
-- Note: password_hash values below are bcrypt hashes of "Password123"
-- Generated with Flask-Bcrypt; use these accounts to log in and test the app.
INSERT INTO users (username, email, password_hash, role) VALUES
('anji_lalli', 'anji.lalli@example.com', '$2b$12$CqjUxvT2sT3nP3d4uH1oXe1zJb3M1hqU7pQKk6Yq0y0m9C9Xk9Zya', 'student'),
('ravi_kumar', 'ravi.kumar@example.com', '$2b$12$CqjUxvT2sT3nP3d4uH1oXe1zJb3M1hqU7pQKk6Yq0y0m9C9Xk9Zya', 'student'),
('sneha_reddy', 'sneha.reddy@example.com', '$2b$12$CqjUxvT2sT3nP3d4uH1oXe1zJb3M1hqU7pQKk6Yq0y0m9C9Xk9Zya', 'student')
ON DUPLICATE KEY UPDATE email = VALUES(email);

-- ---- Students ----
INSERT INTO students (user_id, roll_number, full_name, department, batch_year, phone, address) VALUES
(1, '21A91A0501', 'Lalitha Gangadevi Bobburi', 'Computer Science Engineering', 2026, '9000000001', 'Kurnool, Andhra Pradesh'),
(2, '21A91A0502', 'Ravi Kumar', 'Computer Science Engineering', 2026, '9000000002', 'Hyderabad, Telangana'),
(3, '21A91A0503', 'Sneha Reddy', 'Computer Science Engineering', 2026, '9000000003', 'Kurnool, Andhra Pradesh')
ON DUPLICATE KEY UPDATE full_name = VALUES(full_name);

-- ---- Results (for student 1: Lalitha) ----
INSERT INTO results (student_id, semester_id, subject_id, grade, grade_point, exam_date) VALUES
(1, 1, 1, 'A',  9.00, '2022-12-10'),
(1, 1, 2, 'A+', 10.00, '2022-12-12'),
(1, 1, 3, 'B+', 8.00, '2022-12-14'),
(1, 2, 4, 'A',  9.00, '2023-06-10'),
(1, 2, 5, 'B+', 8.00, '2023-06-12'),
(1, 2, 6, 'A',  9.00, '2023-06-14'),
(1, 3, 7, 'A+', 10.00, '2023-12-10'),
(1, 3, 8, 'A',  9.00, '2023-12-12'),
(1, 3, 9, 'B+', 8.00, '2023-12-14');

-- ---- Results (for student 2: Ravi) ----
INSERT INTO results (student_id, semester_id, subject_id, grade, grade_point, exam_date) VALUES
(2, 1, 1, 'B+', 8.00, '2022-12-10'),
(2, 1, 2, 'B',  7.00, '2022-12-12'),
(2, 1, 3, 'A',  9.00, '2022-12-14'),
(2, 2, 4, 'B+', 8.00, '2023-06-10'),
(2, 2, 5, 'A',  9.00, '2023-06-12'),
(2, 2, 6, 'B',  7.00, '2023-06-14');

-- ---- Results (for student 3: Sneha) ----
INSERT INTO results (student_id, semester_id, subject_id, grade, grade_point, exam_date) VALUES
(3, 1, 1, 'A+', 10.00, '2022-12-10'),
(3, 1, 2, 'A',  9.00, '2022-12-12'),
(3, 1, 3, 'A+', 10.00, '2022-12-14');

-- ---- Sample login logs ----
INSERT INTO login_logs (user_id, username_attempted, ip_address, status) VALUES
(1, 'anji_lalli', '127.0.0.1', 'success'),
(2, 'ravi_kumar', '127.0.0.1', 'success'),
(NULL, 'unknown_user', '127.0.0.1', 'failure');
