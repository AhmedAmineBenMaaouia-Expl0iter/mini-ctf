import hashlib

import pytest

from app import db
from app.models import Submission

FLAG = "CTF{" + "only-used-in-tests-1234" + "}"
URL = "/challenges/old-cipher"


@pytest.fixture
def challenge(add_challenge, login):
    add_challenge(flag_sha256=hashlib.sha256(FLAG.encode()).hexdigest())
    login()


@pytest.fixture
def send(client, challenge):
    return lambda flag: client.post(URL, data={"flag": flag}, follow_redirects=True).text


def attempts(app):
    with app.app_context():
        return [s.correct for s in Submission.query.order_by(Submission.id)]


def test_correct_flag_gives_the_points_and_marks_the_challenge(app, client, send):
    assert "Résolu" not in client.get("/challenges").text
    page = send(FLAG)
    assert "Vous gagnez 100 points" in page
    assert "Challenge résolu" in page
    assert 'name="flag"' not in page
    assert "Résolu" in client.get("/challenges").text
    assert attempts(app) == [True]


def test_correct_flag_counts_once(app, send):
    send(FLAG)
    page = send(FLAG)
    assert "déjà résolu" in page
    assert "Vous gagnez" not in page
    assert attempts(app) == [True]


def test_database_refuses_a_second_solve(app, send):
    send(FLAG)
    with app.app_context():
        first = Submission.query.one()
        db.session.add(Submission(user_id=first.user_id, challenge_id=first.challenge_id, correct=True))
        with pytest.raises(db.exc.IntegrityError):
            db.session.commit()


def test_simultaneous_solve_is_handled(app, send, monkeypatch):
    send(FLAG)
    # The page believes the challenge is unsolved, as it would during two simultaneous requests.
    monkeypatch.setattr("app.challenges.solved_ids", set)
    assert "déjà résolu" in send(FLAG)
    assert attempts(app) == [True]


@pytest.mark.parametrize("flag", ["CTF{wrong}", FLAG.lower(), FLAG + "x", "é", "a" * 64])
def test_wrong_flag_shows_an_error_and_gives_nothing(app, client, send, flag):
    page = send(flag)
    assert "Ce flag est incorrect." in page
    assert "Challenge résolu" not in page
    assert "Résolu" not in client.get("/challenges").text
    assert attempts(app) == [False]


def test_player_can_retry_after_an_error(app, send):
    send("CTF{wrong}")
    send("CTF{wrong}")
    assert "Vous gagnez" in send(f"  {FLAG} ")
    assert attempts(app) == [False, False, True]


@pytest.mark.parametrize(("flag", "message"), [("", "Entrez un flag."), ("a" * 201, "trop long")])
def test_invalid_form_is_not_an_attempt(app, send, flag, message):
    assert message in send(flag)
    assert attempts(app) == []


def test_one_player_does_not_solve_for_another(client, send, register):
    send(FLAG)
    client.post("/deconnexion")
    register("bob")
    client.post("/connexion", data={"username": "bob", "password": "correct-horse"})
    assert "Résolu" not in client.get("/challenges").text
    assert 'name="flag"' in client.get(URL).text


def test_visitor_cannot_submit(app, client, add_challenge):
    add_challenge()
    assert client.post(URL, data={"flag": FLAG}).location.startswith("/connexion")
    assert attempts(app) == []


def test_form_is_protected_against_csrf(app, client, challenge):
    app.config["WTF_CSRF_ENABLED"] = True
    assert client.post(URL, data={"flag": FLAG}).status_code == 400
    assert attempts(app) == []
