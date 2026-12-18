from flask import Blueprint

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def home():
    return {"service": "OpsPulse", "message": "Welcome to the OpsPulse API"}
