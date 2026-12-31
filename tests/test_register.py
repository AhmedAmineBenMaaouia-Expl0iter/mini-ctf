import pytest

from app.models import User


def users(app):
    with app.app_context():
        return User.query.all()


def test_register_creates_a_hashed_account_and_goes_to_login(app, client, register):
    response = register()
    assert response.status_code == 302
    assert response.location == "/connexion"
    assert "Votre compte est créé" in client.get("/connexion").text
    [user] = users(app)
    assert user.username == "alice"
    assert "correct-horse" not in user.password_hash
    assert user.check_password("correct-horse")
    assert not user.check_password("wrong-password")


@pytest.mark.parametrize("name", ["alice", "ALICE"])
def test_duplicate_name_is_refused(app, register, name):
    register()
    response = register(name)
    assert response.status_code == 200
    assert "déjà pris" in response.text
    assert len(users(app)) == 1


@pytest.mark.parametrize(("data", "message"), [
    ({"password": "1234567"}, "de 8 à 128"),
    ({"confirm": "something-else"}, "sont différents"),
    ({"username": "al"}, "de 3 à 30"),
    ({"username": "al ice"}, "Utilisez seulement"),
    ({"username": "alice\n"}, "Utilisez seulement"),
    ({"username": ""}, "Choisissez un nom"),
])
def test_invalid_form_creates_no_account(app, register, data, message):
    assert message in register(**data).text
    assert users(app) == []


def test_eight_characters_are_enough(register):
    assert register(password="12345678").location == "/connexion"


def test_form_is_protected_against_csrf(app, register):
    app.config["WTF_CSRF_ENABLED"] = True
    assert register().status_code == 400
    assert users(app) == []
