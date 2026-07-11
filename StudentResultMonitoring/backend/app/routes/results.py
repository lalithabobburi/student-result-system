"""
REST API endpoints for semester-wise results, SGPA/CGPA computation,
and searching results by semester.
"""

from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user

from app.models import Student, Semester, Subject, Result

results_bp = Blueprint("results_api", __name__, url_prefix="/api/results")


def _compute_sgpa(results):
    """SGPA = sum(credits * grade_point) / sum(credits) for one semester."""
    total_credits = 0
    weighted_sum = 0.0
    for r in results:
        credits = r.subject.credits
        total_credits += credits
        weighted_sum += credits * float(r.grade_point)
    if total_credits == 0:
        return 0.0
    return round(weighted_sum / total_credits, 2)


def _get_student_or_404():
    student = Student.query.filter_by(user_id=current_user.id).first()
    return student


@results_bp.route("/semesters", methods=["GET"])
@login_required
def list_semesters():
    """Return all semesters that have at least one recorded result for this student."""
    student = _get_student_or_404()
    if not student:
        return jsonify({"success": False, "errors": ["Student not found."]}), 404

    semester_ids = {r.semester_id for r in student.results}
    semesters = Semester.query.filter(Semester.id.in_(semester_ids)).order_by(
        Semester.semester_number
    ).all()
    return jsonify({
        "success": True,
        "semesters": [{"id": s.id, "number": s.semester_number, "name": s.semester_name}
                      for s in semesters],
    })


@results_bp.route("/semester/<int:semester_number>", methods=["GET"])
@login_required
def get_semester_result(semester_number):
    """Return subject-wise results and SGPA for one semester."""
    student = _get_student_or_404()
    if not student:
        return jsonify({"success": False, "errors": ["Student not found."]}), 404

    semester = Semester.query.filter_by(semester_number=semester_number).first()
    if not semester:
        return jsonify({"success": False, "errors": ["Semester not found."]}), 404

    results = Result.query.filter_by(student_id=student.id, semester_id=semester.id).all()
    subject_rows = [{
        "subject_code": r.subject.subject_code,
        "subject_name": r.subject.subject_name,
        "credits": r.subject.credits,
        "grade": r.grade,
        "grade_point": float(r.grade_point),
    } for r in results]

    return jsonify({
        "success": True,
        "semester": semester.semester_name,
        "subjects": subject_rows,
        "sgpa": _compute_sgpa(results),
    })


@results_bp.route("/cgpa", methods=["GET"])
@login_required
def get_cgpa():
    """Compute CGPA across all semesters completed so far."""
    student = _get_student_or_404()
    if not student:
        return jsonify({"success": False, "errors": ["Student not found."]}), 404

    all_results = student.results
    total_credits = sum(r.subject.credits for r in all_results)
    weighted_sum = sum(r.subject.credits * float(r.grade_point) for r in all_results)
    cgpa = round(weighted_sum / total_credits, 2) if total_credits else 0.0

    # Per-semester SGPA breakdown
    semester_map = {}
    for r in all_results:
        semester_map.setdefault(r.semester_id, []).append(r)

    sgpa_breakdown = []
    for semester_id, results in semester_map.items():
        semester = Semester.query.get(semester_id)
        sgpa_breakdown.append({
            "semester": semester.semester_name,
            "semester_number": semester.semester_number,
            "sgpa": _compute_sgpa(results),
        })
    sgpa_breakdown.sort(key=lambda x: x["semester_number"])

    return jsonify({"success": True, "cgpa": cgpa, "sgpa_breakdown": sgpa_breakdown})


@results_bp.route("/search", methods=["GET"])
@login_required
def search_results():
    """
    Search results by semester number and/or subject keyword.
    Example: /api/results/search?semester=3&subject=data
    """
    student = _get_student_or_404()
    if not student:
        return jsonify({"success": False, "errors": ["Student not found."]}), 404

    semester_number = request.args.get("semester", type=int)
    subject_keyword = request.args.get("subject", type=str, default="").strip().lower()

    query = Result.query.filter_by(student_id=student.id)
    if semester_number:
        semester = Semester.query.filter_by(semester_number=semester_number).first()
        if not semester:
            return jsonify({"success": True, "results": []})
        query = query.filter_by(semester_id=semester.id)

    matched = []
    for r in query.all():
        if subject_keyword and subject_keyword not in r.subject.subject_name.lower():
            continue
        matched.append({
            "semester": r.semester.semester_name,
            "subject_code": r.subject.subject_code,
            "subject_name": r.subject.subject_name,
            "grade": r.grade,
            "grade_point": float(r.grade_point),
        })

    return jsonify({"success": True, "results": matched})
