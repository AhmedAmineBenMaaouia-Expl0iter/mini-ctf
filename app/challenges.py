from flask import Blueprint, render_template
from flask_login import login_required

from app import CATEGORIES
from app.models import Challenge

bp = Blueprint("challenges", __name__, url_prefix="/challenges")


@bp.get("")
@login_required
def index():
    groups = {category: [] for category in CATEGORIES}
    for challenge in Challenge.query.order_by(Challenge.points, Challenge.title):
        groups[challenge.category].append(challenge)
    return render_template("challenges.html", groups=groups, categories=CATEGORIES)
