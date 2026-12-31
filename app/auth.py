from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user
from flask_wtf import FlaskForm
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash
from wtforms import PasswordField, StringField, SubmitField
from wtforms.validators import EqualTo, InputRequired, Length, Regexp

from app import db
from app.models import User

bp = Blueprint("auth", __name__)

# Checked when the name is unknown, so that both failures take the same time.
UNKNOWN_USER_HASH = generate_password_hash("unknown user")


class RegisterForm(FlaskForm):
    username = StringField("Nom d'utilisateur", [
        InputRequired("Choisissez un nom d'utilisateur."),
        Length(3, 30, "Le nom doit contenir de 3 à 30 caractères."),
        Regexp(r"^[A-Za-z0-9_-]+\Z", message="Utilisez seulement des lettres sans accent, des chiffres, - et _."),
    ])
    password = PasswordField("Mot de passe", [
        InputRequired("Choisissez un mot de passe."),
        Length(8, 128, "Le mot de passe doit contenir de 8 à 128 caractères."),
    ])
    confirm = PasswordField("Confirmez le mot de passe", [
        EqualTo("password", "Les deux mots de passe sont différents."),
    ])
    submit = SubmitField("Créer mon compte")


class LoginForm(FlaskForm):
    username = StringField("Nom d'utilisateur", [InputRequired("Entrez votre nom d'utilisateur.")])
    password = PasswordField("Mot de passe", [InputRequired("Entrez votre mot de passe.")])
    submit = SubmitField("Se connecter")


def is_local(target):
    """Accept only a path of this site, to avoid redirecting to another one."""
    return target.startswith("/") and not target.startswith("//") and "\\" not in target and target.isprintable()


@bp.route("/inscription", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("challenges.index"))
    form = RegisterForm()
    if form.validate_on_submit():
        user = User(username=form.username.data)
        user.set_password(form.password.data)
        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            form.username.errors = ["Ce nom d'utilisateur est déjà pris."]
        else:
            flash("Votre compte est créé. Vous pouvez vous connecter.")
            return redirect(url_for("auth.login"))
    return render_template("register.html", form=form)


@bp.route("/connexion", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("challenges.index"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        password_hash = user.password_hash if user else UNKNOWN_USER_HASH
        if check_password_hash(password_hash, form.password.data) and user:
            login_user(user)
            target = request.args.get("next", "")
            return redirect(target if is_local(target) else url_for("challenges.index"))
        flash("Nom d'utilisateur ou mot de passe incorrect.")
    return render_template("login.html", form=form)


@bp.post("/deconnexion")
def logout():
    logout_user()
    flash("Vous êtes déconnecté.")
    return redirect(url_for("home"))
