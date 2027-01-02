import hashlib
import hmac
from pathlib import Path

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    send_from_directory,
    url_for,
)
from flask_login import current_user, login_required
from flask_wtf import FlaskForm
from sqlalchemy.exc import IntegrityError
from wtforms import StringField, SubmitField
from wtforms.validators import InputRequired, Length

from app import CATEGORIES, db
from app.models import Challenge, Submission

bp = Blueprint("challenges", __name__, url_prefix="/challenges")


class FlagForm(FlaskForm):
    flag = StringField("Flag", [InputRequired("Entrez un flag."), Length(max=200, message="Ce flag est trop long.")])
    submit = SubmitField("Valider")


def solved_ids():
    """Return the ids of the challenges solved by the current player."""
    solved = Submission.query.filter_by(user_id=current_user.id, correct=True)
    return {submission.challenge_id for submission in solved}


@bp.get("")
@login_required
def index():
    groups = {category: [] for category in CATEGORIES}
    for challenge in Challenge.query.order_by(Challenge.points, Challenge.title):
        groups[challenge.category].append(challenge)
    return render_template("challenges.html", groups=groups, categories=CATEGORIES, solved=solved_ids())


def get_challenge(slug):
    return Challenge.query.filter_by(slug=slug).first_or_404()


def is_correct(challenge, flag):
    digest = hashlib.sha256(flag.encode()).hexdigest()
    return hmac.compare_digest(digest, challenge.flag_sha256)


@bp.route("/<slug>", methods=["GET", "POST"])
@login_required
def detail(slug):
    challenge = get_challenge(slug)
    solved = challenge.id in solved_ids()
    form = FlagForm()
    if form.validate_on_submit():
        if solved:
            flash("Vous avez déjà résolu ce challenge.")
            return redirect(url_for("challenges.detail", slug=slug))
        correct = is_correct(challenge, form.flag.data.strip())
        db.session.add(Submission(user_id=current_user.id, challenge_id=challenge.id, correct=correct))
        try:
            db.session.commit()
        except IntegrityError:
            # The same flag was accepted by another request in the meantime.
            db.session.rollback()
            flash("Vous avez déjà résolu ce challenge.")
            return redirect(url_for("challenges.detail", slug=slug))
        if correct:
            flash(f"Bravo ! Vous gagnez {challenge.points} points.")
            return redirect(url_for("challenges.detail", slug=slug))
        form.flag.errors = ["Ce flag est incorrect."]
    return render_template(
        "challenge.html", challenge=challenge, categories=CATEGORIES, form=form, solved=solved)


@bp.get("/<slug>/files/<path:name>")
@login_required
def download(slug, name):
    challenge = get_challenge(slug)
    # Only the files listed in challenge.yml can be downloaded.
    if name not in challenge.files:
        abort(404)
    folder = Path(current_app.config["CHALLENGES_DIR"]).resolve() / challenge.slug / "files"
    return send_from_directory(folder, name, as_attachment=True)
