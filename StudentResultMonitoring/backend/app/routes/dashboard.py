"""
Dashboard, profile, about, and contact page routes.
"""

from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user

from app.models import Student, Result
from app.utils.security import is_valid_email

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def home():
    return render_template("index.html")


@dashboard_bp.route("/dashboard")
@login_required
def dashboard_page():
    student = Student.query.filter_by(user_id=current_user.id).first()
    total_subjects = Result.query.filter_by(student_id=student.id).count() if student else 0
    return render_template("dashboard.html", student=student, total_subjects=total_subjects)


@dashboard_bp.route("/profile", methods=["GET"])
@login_required
def profile_page():
    student = Student.query.filter_by(user_id=current_user.id).first()
    return render_template("profile.html", student=student, user=current_user)


@dashboard_bp.route("/api/profile", methods=["PUT"])
@login_required
def update_profile():
    """Allow a student to update non-sensitive profile fields."""
    from app.extensions import db

    student = Student.query.filter_by(user_id=current_user.id).first()
    if not student:
        return jsonify({"success": False, "errors": ["Student profile not found."]}), 404

    data = request.get_json(silent=True) or request.form
    phone = (data.get("phone") or "").strip()
    address = (data.get("address") or "").strip()

    if phone and not phone.replace("+", "").isdigit():
        return jsonify({"success": False, "errors": ["Phone number is invalid."]}), 400

    student.phone = phone or student.phone
    student.address = address or student.address
    db.session.commit()
    return jsonify({"success": True, "message": "Profile updated successfully."})


@dashboard_bp.route("/results")
@login_required
def results_page():
    return render_template("results.html")


@dashboard_bp.route("/about")
def about_page():
    return render_template("about.html")


@dashboard_bp.route("/contact", methods=["GET"])
def contact_page():
    return render_template("contact.html")


@dashboard_bp.route("/api/contact", methods=["POST"])
def contact_submit():
    data = request.get_json(silent=True) or request.form
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip()
    message = (data.get("message") or "").strip()

    errors = []
    if not name:
        errors.append("Name is required.")
    if not is_valid_email(email):
        errors.append("A valid email is required.")
    if not message or len(message) < 10:
        errors.append("Message must be at least 10 characters.")

    if errors:
        return jsonify({"success": False, "errors": errors}), 400

    # In a production system this would be persisted or emailed.
    return jsonify({"success": True, "message": "Thank you! We'll get back to you soon."})
