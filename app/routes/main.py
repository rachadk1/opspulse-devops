from flask import Blueprint, render_template

main_bp = Blueprint("main", __name__)


@main_bp.get("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@main_bp.get("/")
def home():
    return {"service": "OpsPulse", "message": "Welcome to the OpsPulse API"}
