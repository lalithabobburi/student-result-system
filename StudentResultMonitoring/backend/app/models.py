"""
SQLAlchemy ORM models mapping to the MySQL schema defined in database/database.sql.
"""

from datetime import datetime
from flask_login import UserMixin
from app.extensions import db


class User(db.Model, UserMixin):
    """Login credentials table - separate from student profile data."""
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="student", nullable=False)
    is_active_account = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    student = db.relationship("Student", backref="user", uselist=False,
                               cascade="all, delete-orphan")

    def get_id(self):
        # Required by Flask-Login
        return str(self.id)


class Student(db.Model):
    """Student profile information, linked 1:1 with a User account."""
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    roll_number = db.Column(db.String(30), unique=True, nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    department = db.Column(db.String(80), nullable=False)
    batch_year = db.Column(db.Integer, nullable=False)
    phone = db.Column(db.String(15))
    address = db.Column(db.String(255))
    profile_image = db.Column(db.String(255), default="default.png")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    results = db.relationship("Result", backref="student", lazy=True,
                               cascade="all, delete-orphan")


class Semester(db.Model):
    """Semester master table, e.g. Semester 1 ... Semester 8."""
    __tablename__ = "semesters"

    id = db.Column(db.Integer, primary_key=True)
    semester_number = db.Column(db.Integer, unique=True, nullable=False)
    semester_name = db.Column(db.String(50), nullable=False)

    subjects = db.relationship("Subject", backref="semester", lazy=True)


class Subject(db.Model):
    """Subjects offered within a given semester."""
    __tablename__ = "subjects"

    id = db.Column(db.Integer, primary_key=True)
    semester_id = db.Column(db.Integer, db.ForeignKey("semesters.id"), nullable=False)
    subject_code = db.Column(db.String(20), unique=True, nullable=False)
    subject_name = db.Column(db.String(120), nullable=False)
    credits = db.Column(db.Integer, nullable=False, default=3)

    results = db.relationship("Result", backref="subject", lazy=True)


class Result(db.Model):
    """A student's grade for a subject within a semester."""
    __tablename__ = "results"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False)
    semester_id = db.Column(db.Integer, db.ForeignKey("semesters.id"), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)
    grade = db.Column(db.String(5), nullable=False)       # e.g. 'A', 'B+'
    grade_point = db.Column(db.Numeric(3, 2), nullable=False)  # e.g. 9.00
    exam_date = db.Column(db.Date)

    semester = db.relationship("Semester")


class LoginLog(db.Model):
    """Audit trail of login attempts, used for Prometheus metrics and security review."""
    __tablename__ = "login_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    username_attempted = db.Column(db.String(50))
    ip_address = db.Column(db.String(45))
    status = db.Column(db.String(20), nullable=False)  # 'success' or 'failure'
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
