import pytest
from flask_login import login_required


@pytest.fixture
def app(app):
    @app.get("/reserved")
    @login_required
    def reserved():
        return "Players only"

    return app


def test_login_then_logout(client, login):
    assert login().location == "/challenges"
    assert "alice" in client.get("/").text
    assert client.get("/reserved").text == "Players only"
    assert client.post("/deconnexion").location == "/"
    assert "alice" not in client.get("/").text
    assert client.get("/reserved").status_code == 302


def test_name_is_not_case_sensitive(login):
    assert login("ALICE").location == "/challenges"


def test_wrong_name_and_wrong_password_show_the_same_message(client, login):
    pages = [login(password="wrong-password").text, login(username="nobody").text]
    for page in pages:
        assert "Nom d&#39;utilisateur ou mot de passe incorrect." in page
    assert client.get("/reserved").status_code == 302


def test_visitor_is_sent_to_login_then_back(client, login):
    response = client.get("/reserved")
    assert response.location == "/connexion?next=%2Freserved"
    assert login(url=response.location).location == "/reserved"


@pytest.mark.parametrize("target", ["https://evil.test", "//evil.test", "/\\evil.test", "/%09/evil.test", "evil"])
def test_login_never_redirects_to_another_site(login, target):
    assert login(url=f"/connexion?next={target}").location == "/challenges"


def test_logout_needs_a_post(client, login):
    login()
    assert client.get("/deconnexion").status_code == 405


def test_logout_twice_is_harmless(client):
    assert client.post("/deconnexion").location == "/"


def test_logged_in_player_skips_login_and_register(client, login):
    login()
    assert client.get("/connexion").location == "/challenges"
    assert client.get("/inscription").location == "/challenges"
