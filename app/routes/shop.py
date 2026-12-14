from flask import Blueprint, render_template

shop_bp = Blueprint("shop", __name__, url_prefix="/stationery")

@shop_bp.get("/")
def stationery():
    return render_template("pages/stationery.html")
