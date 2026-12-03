"""Blueprint routes for the ScholarDesk student directory CRUD workflow."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from .db import (
    create_student,
    delete_student,
    get_dashboard_stats,
    get_student_or_404,
    list_students,
    update_student,
)
from .validators import ALLOWED_STATUSES, SEMESTER_OPTIONS, parse_and_validate_student


portal_bp = Blueprint("portal", __name__)

STATUS_FILTERS = ("All",) + ALLOWED_STATUSES


@portal_bp.route("/")
def dashboard():
    query = request.args.get("q", "").strip()
    status = request.args.get("status", "All").strip()
    if status not in STATUS_FILTERS:
        status = "All"

    sort = request.args.get("sort", "name").strip()
    if sort not in ("name", "roll", "newest"):
        sort = "name"

    students = list_students(query=query, status=status, sort=sort)
    stats = get_dashboard_stats()
    return render_template(
        "dashboard.html",
        students=students,
        stats=stats,
        query=query,
        active_status=status,
        active_sort=sort,
        status_filters=STATUS_FILTERS,
    )


@portal_bp.route("/students/add", methods=["GET", "POST"])
def add_student():
    form_data = {
        "roll_number": "",
        "full_name": "",
        "department": "",
        "semester": "4th Semester",
        "email": "",
        "status": "Active",
        "notes": "",
    }
    errors = {}

    if request.method == "POST":
        form_data, errors = parse_and_validate_student(request.form)
        if not errors:
            new_id = create_student(form_data)
            flash(
                f"Enrolled {form_data['full_name']} ({form_data['roll_number']}).",
                "success",
            )
            return redirect(url_for("portal.view_student", student_id=new_id))

    return render_template(
        "student_form.html",
        student=form_data,
        errors=errors,
        editing=False,
        statuses=ALLOWED_STATUSES,
        semesters=SEMESTER_OPTIONS,
    )


@portal_bp.route("/students/<int:student_id>")
def view_student(student_id):
    student = get_student_or_404(student_id)
    return render_template("profile.html", student=student)


@portal_bp.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
def edit_student(student_id):
    existing = get_student_or_404(student_id)
    student_data = dict(existing)
    errors = {}

    if request.method == "POST":
        values, errors = parse_and_validate_student(request.form, existing_id=student_id)
        if not errors:
            update_student(student_id, values)
            flash(
                f"Updated profile for {values['full_name']} ({values['roll_number']}).",
                "success",
            )
            return redirect(url_for("portal.view_student", student_id=student_id))
        student_data = {**student_data, **values}

    return render_template(
        "student_form.html",
        student=student_data,
        errors=errors,
        editing=True,
        statuses=ALLOWED_STATUSES,
        semesters=SEMESTER_OPTIONS,
    )


@portal_bp.route("/students/<int:student_id>/remove", methods=["GET", "POST"])
def remove_student(student_id):
    student = get_student_or_404(student_id)
    if request.method == "POST":
        delete_student(student_id)
        flash(
            f"Removed {student['full_name']} ({student['roll_number']}) from the directory.",
            "success",
        )
        return redirect(url_for("portal.dashboard"))
    return render_template("confirm_delete.html", student=student)
