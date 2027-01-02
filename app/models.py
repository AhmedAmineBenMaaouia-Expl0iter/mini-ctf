from datetime import UTC, datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app import db


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    # NOCASE: "Alice" and "alice" are the same name.
    username = db.Column(db.String(30, collation="NOCASE"), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC))

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Challenge(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(80), unique=True, nullable=False)
    title = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(20), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)
    points = db.Column(db.Integer, nullable=False)
    author = db.Column(db.String(80), nullable=False)
    description = db.Column(db.Text, nullable=False)
    flag_sha256 = db.Column(db.String(64), nullable=False)
    hint = db.Column(db.Text)
    url = db.Column(db.String(255))
    files = db.Column(db.JSON, nullable=False, default=list)


class Submission(db.Model):
    """One attempt. The submitted text is not kept, because a wrong flag may be almost right."""

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.ForeignKey("user.id"), nullable=False, index=True)
    challenge_id = db.Column(db.ForeignKey("challenge.id"), nullable=False)
    correct = db.Column(db.Boolean, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC))

    # The database itself refuses a second correct answer, even with two simultaneous requests.
    __table_args__ = (
        db.Index("one_solve_per_player", "user_id", "challenge_id", unique=True, sqlite_where=db.text("correct")),
    )
