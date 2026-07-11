"""
Authentication routes: registration, login, logout.
Session-based auth via Flask-Login (simple and ideal for a student project;
could be swapped for JWT for a pure API client).
"""

from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user

from app.extensions import db, bcrypt
from app.models import User, Student, LoginLog
from app.utils.security import (
    is_valid_email, is_strong_password, is_valid_roll_number, hash_password
)
from app.routes.metrics import LOGIN_SUCCESS_TOTAL, LOGIN_FAILURE_TOTAL, ACTIVE_SESSIONS

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET"])
def register_page():
    return render_template("register.html")


@auth_bp.route("/api/register", methods=["POST"])
def register():
    """Create a new user + linked student profile."""
    data = request.get_json(silent=True) or request.form

    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    full_name = (data.get("full_name") or "").strip()
    roll_number = (data.get("roll_number") or "").strip()
    department = (data.get("department") or "").strip()
    batch_year = data.get("batch_year")

    # ---- Server-side validation ----
    errors = []
    if not username or len(username) < 3:
        errors.append("Username must be at least 3 characters long.")
    if not is_valid_email(email):
        errors.append("Please provide a valid email address.")
    if not is_strong_password(password):
        errors.append("Password must be at least 8 characters and include a letter and a number.")
    if not full_name:
        errors.append("Full name is required.")
    if not is_valid_roll_number(roll_number):
        errors.append("Roll number must be 4-20 alphanumeric characters.")
    if not department:
        errors.append("Department is required.")
    try:
        batch_year = int(batch_year)
    except (TypeError, ValueError):
        errors.append("Batch year must be a valid number.")

    if User.query.filter_by(username=username).first():
        errors.append("Username already taken.")
    if User.query.filter_by(email=email).first():
        errors.append("Email already registered.")
    if Student.query.filter_by(roll_number=roll_number).first():
        errors.append("Roll number already registered.")

    if errors:
        return jsonify({"success": False, "errors": errors}), 400

    # ---- Create records ----
    new_user = User(
        username=username,
        email=email,
        password_hash=hash_password(password),
        role="student",
    )
    db.session.add(new_user)
    db.session.flush()  # get new_user.id before commit

    new_student = Student(
        user_id=new_user.id,
        roll_number=roll_number,
        full_name=full_name,
        department=department,
        batch_year=batch_year,
    )
    db.session.add(new_student)
    db.session.commit()

    return jsonify({"success": True, "message": "Registration successful. Please log in."}), 201


@auth_bp.route("/login", methods=["GET"])
def login_page():
    return render_template("login.html")


@auth_bp.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or request.form
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    ip_address = request.remote_addr

    user = User.query.filter(
        (User.username == username) | (User.email == username.lower())
    ).first()

    if user and bcrypt.check_password_hash(user.password_hash, password):
        login_user(user)
        LOGIN_SUCCESS_TOTAL.inc()
        ACTIVE_SESSIONS.inc()
        db.session.add(LoginLog(
            user_id=user.id, username_attempted=username,
            ip_address=ip_address, status="success", timestamp=datetime.utcnow()
        ))
        db.session.commit()
        return jsonify({"success": True, "redirect": url_for("dashboard.dashboard_page")}), 200

    LOGIN_FAILURE_TOTAL.inc()
    db.session.add(LoginLog(
        user_id=user.id if user else None, username_attempted=username,
        ip_address=ip_address, status="failure", timestamp=datetime.utcnow()
    ))
    db.session.commit()
    return jsonify({"success": False, "errors": ["Invalid username or password."]}), 401


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    ACTIVE_SESSIONS.dec()
    flash("You have been logged out.")
    return redirect(url_for("auth.login_page"))
