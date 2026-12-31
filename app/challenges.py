from pathlib import Path

from flask import Blueprint, abort, current_app, render_template, send_from_directory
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


def get_challenge(slug):
    return Challenge.query.filter_by(slug=slug).first_or_404()


@bp.get("/<slug>")
@login_required
def detail(slug):
    return render_template("challenge.html", challenge=get_challenge(slug), categories=CATEGORIES)


@bp.get("/<slug>/files/<path:name>")
@login_required
def download(slug, name):
    challenge = get_challenge(slug)
    # Only the files listed in challenge.yml can be downloaded.
    if name not in challenge.files:
        abort(404)
    folder = Path(current_app.config["CHALLENGES_DIR"]).resolve() / challenge.slug / "files"
    return send_from_directory(folder, name, as_attachment=True)
