import os

from student_portal import create_app


app = create_app()


if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_DEBUG", "").strip() == "1"
    app.run(debug=debug_mode)
