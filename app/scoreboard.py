from flask import Blueprint, render_template
from flask_login import login_required

from app import db
from app.models import Challenge, Submission, User

bp = Blueprint("scoreboard", __name__)


def ranking():
    """Return (username, score) rows, best first. On a tie, the first to reach the score is ahead."""
    score = db.func.coalesce(db.func.sum(Challenge.points), 0).label("score")
    # A player without any solve has had 0 points since registration.
    reached_at = db.func.coalesce(db.func.max(Submission.created_at), User.created_at)
    return db.session.execute(
        db.select(User.username, score)
        .outerjoin(Submission, db.and_(Submission.user_id == User.id, Submission.correct))
        .outerjoin(Challenge, Challenge.id == Submission.challenge_id)
        .group_by(User.id)
        .order_by(score.desc(), reached_at, User.id)
    ).all()


@bp.get("/classement")
@login_required
def index():
    return render_template("scoreboard.html", ranking=ranking())
