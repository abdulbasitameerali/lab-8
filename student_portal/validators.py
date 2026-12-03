"""Form sanitization and field-level validation for student records."""

import re

from .db import roll_number_exists


ALLOWED_STATUSES = ("Active", "On Leave", "Graduated")

SEMESTER_OPTIONS = (
    "1st Semester",
    "2nd Semester",
    "3rd Semester",
    "4th Semester",
    "5th Semester",
    "6th Semester",
    "7th Semester",
    "8th Semester",
)

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def parse_and_validate_student(form, existing_id=None):
    """Extract form inputs, normalize values, and return (data, field_errors)."""
    data = {
        "roll_number": form.get("roll_number", "").strip().upper(),
        "full_name": form.get("full_name", "").strip(),
        "department": form.get("department", "").strip(),
        "semester": form.get("semester", "").strip(),
        "email": form.get("email", "").strip(),
        "status": form.get("status", "Active").strip() or "Active",
        "notes": form.get("notes", "").strip(),
    }

    errors = {}

    if not data["roll_number"]:
        errors["roll_number"] = "Roll number is required (e.g. 24-ST-022)."
    elif len(data["roll_number"]) > 24:
        errors["roll_number"] = "Roll number must be 24 characters or fewer."
    elif roll_number_exists(data["roll_number"], exclude_id=existing_id):
        errors["roll_number"] = f"Roll number {data['roll_number']} is already assigned to another student."

    if not data["full_name"]:
        errors["full_name"] = "Full name is required."
    elif len(data["full_name"]) < 2:
        errors["full_name"] = "Full name must be at least 2 characters."

    if not data["department"]:
        errors["department"] = "Department is required."

    if not data["semester"]:
        errors["semester"] = "Semester is required."

    if data["email"] and not EMAIL_PATTERN.match(data["email"]):
        errors["email"] = "Enter a valid email address or leave this field blank."

    if data["status"] not in ALLOWED_STATUSES:
        errors["status"] = "Choose a valid standing status."

    if len(data["notes"]) > 2000:
        errors["notes"] = "Notes cannot exceed 2000 characters."

    return data, errors
