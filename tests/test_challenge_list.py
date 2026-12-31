import re

from app import CATEGORIES

EMPTY = "Aucun challenge dans cette catégorie"


def section(page, name):
    return re.search(rf"<h2>{name}</h2>(.*?)</section>", page, re.DOTALL).group(1)


def test_visitor_must_log_in(client):
    assert client.get("/challenges").location == "/connexion?next=%2Fchallenges"


def test_every_category_is_shown_even_when_empty(client, login):
    login()
    page = client.get("/challenges").text
    for name in CATEGORIES.values():
        assert EMPTY in section(page, name)


def test_challenge_appears_in_its_category_only(client, login, add_challenge):
    add_challenge(title="<b>Old</b> cipher", points=150, difficulty="moyen")
    login()
    page = client.get("/challenges").text
    crypto = section(page, "Crypto")
    assert "&lt;b&gt;Old&lt;/b&gt; cipher" in crypto
    assert "Moyen" in crypto
    assert "150 points" in crypto
    assert EMPTY not in crypto
    assert EMPTY in section(page, "Web")


def test_easiest_challenges_come_first(client, login, add_challenge):
    add_challenge("hard", title="Hard one", points=300)
    add_challenge("easy", title="Easy one", points=50)
    login()
    page = client.get("/challenges").text
    assert page.index("Easy one") < page.index("Hard one")
