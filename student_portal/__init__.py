"""Application factory for Abdul Basit's ScholarDesk CRUD app (24-ST-022)."""

import os
from pathlib import Path

from flask import Flask, render_template

from .db import close_db, get_dashboard_stats, init_db
from .routes import portal_bp
from .security import register_csrf


def create_app(test_config=None):
    """Create and configure the Flask application instance."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-scholardesk-24-st-022-key"),
        DATABASE=str(Path(app.instance_path) / "scholardesk.db"),
    )

    if test_config is not None:
        app.config.update(test_config)

    app.teardown_appcontext(close_db)
    register_csrf(app)
    app.register_blueprint(portal_bp)

    @app.context_processor
    def inject_portal_identity():
        try:
            sidebar_stats = get_dashboard_stats()
        except Exception:
            sidebar_stats = {"total": 0, "active": 0, "on_leave": 0, "departments": 0}
        return {
            "portal_owner": "Abdul Basit",
            "portal_roll": "24-ST-022",
            "sidebar_stats": sidebar_stats,
        }

    @app.errorhandler(400)
    def handle_bad_request(err):
        return (
            render_template(
                "error.html",
                code=400,
                heading="Request could not be verified",
                message=err.description or "Please return to the form and try again.",
            ),
            400,
        )

    @app.errorhandler(404)
    def handle_not_found(err):
        return (
            render_template(
                "error.html",
                code=404,
                heading="Page or student not found",
                message=err.description or "The record you requested does not exist.",
            ),
            404,
        )

    with app.app_context():
        init_db()

    return app
