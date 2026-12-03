"""Session-backed CSRF protection for POST forms."""

import hmac
import secrets

from flask import abort, request, session


def get_csrf_token():
    """Return the active session CSRF token, creating one if absent."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]


def register_csrf(app):
    """Attach CSRF enforcement and template helper to the Flask app."""

    @app.before_request
    def verify_post_csrf():
        if request.method == "POST":
            submitted = request.form.get("csrf_token", "")
            expected = session.get("csrf_token", "")
            if not expected or not hmac.compare_digest(submitted, expected):
                abort(
                    400,
                    description="Your session token is missing or expired. Please reload the form and try again.",
                )

    @app.context_processor
    def expose_csrf():
        return {"csrf_token": get_csrf_token}
