from flask import Blueprint, flash, redirect, render_template, url_for
from flask_wtf import FlaskForm
from sqlalchemy.exc import IntegrityError
from wtforms import PasswordField, StringField, SubmitField
from wtforms.validators import EqualTo, InputRequired, Length, Regexp

from app import db
from app.models import User

bp = Blueprint("auth", __name__)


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


@bp.route("/inscription", methods=["GET", "POST"])
def register():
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


@bp.get("/connexion")
def login():
    return render_template("login.html")
