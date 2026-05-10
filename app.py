from flask import Flask

from models.db import create_tables
from routes.admin import admin_bp
from routes.member import member_bp
from routes.auth import auth_bp

# ================== ADDED IMPORT ==================
from utils.semester_helper import ensure_session_semester
# ==================================================

# ================== ADDED IMPORT ==================
from utils.semester_guard import block_if_read_only
# ==================================================

app = Flask(__name__)

# Load config
app.config.from_object("config")
app.secret_key = app.config.get("SECRET_KEY", "fallback-secret-key")

# ================== ADDED CODE ==================
@app.before_request
def load_active_semester():
    ensure_session_semester()
# ================================================

# ================== ADDED CODE ==================
@app.before_request
def enforce_read_only():
    from flask import request

    # Skip auth & static
    if request.endpoint and (
        request.endpoint.startswith("auth.") or
        request.endpoint.startswith("static")
    ):
        return

    if request.method == "POST":
        block_if_read_only()

# ================================================

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(member_bp)

@app.route("/")
def home():
    return "CIE Secure Attendance System Running"

@app.context_processor
def inject_semester_state():
    from utils.semester_guard import is_active_semester
    return {
        "read_only": not is_active_semester()
    }


if __name__ == "__main__":
    create_tables()
    app.run(debug=True)
