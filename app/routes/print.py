from flask import Blueprint, render_template

print_bp = Blueprint("print", __name__, url_prefix="/print")

@print_bp.get("/")
def print_page():
    return render_template("pages/print.html")
