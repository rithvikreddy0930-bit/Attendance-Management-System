
from flask import Blueprint, render_template, request, redirect, session
import sqlite3

auth_bp = Blueprint("auth", __name__)

def get_admin(email, password):
    conn = sqlite3.connect("database/attendance.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name FROM admins WHERE email=? AND password=?",
        (email, password)
    )
    admin = cursor.fetchone()
    conn.close()
    return admin


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        admin = get_admin(email, password)

        if admin:
            session["admin_logged_in"] = True
            session["admin_id"] = admin[0]
            session["admin_name"] = admin[1]
            return redirect("/admin")
        else:
            return render_template("error.html", message="Invalid credentials")

    return render_template("admin/login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect("/login")
