from datetime import UTC, datetime, timedelta

import pytest

from app import db
from app.models import Challenge, Submission, User
from app.scoreboard import ranking

START = datetime(2027, 1, 2, tzinfo=UTC)


@pytest.fixture
def play(app, add_challenge):
    """Create the players in order, then record attempts: (player, challenge, minute, correct)."""
    for slug, points in {"easy": 100, "medium": 200, "hard": 300}.items():
        add_challenge(slug, points=points)

    def record(players, attempts):
        with app.app_context():
            for i, name in enumerate(players):
                db.session.add(User(username=name, password_hash="x", created_at=START + timedelta(seconds=i)))
            db.session.flush()
            for player, slug, minute, correct in attempts:
                db.session.add(Submission(
                    user_id=User.query.filter_by(username=player).one().id,
                    challenge_id=Challenge.query.filter_by(slug=slug).one().id,
                    created_at=START + timedelta(minutes=minute),
                    correct=correct,
                ))
            db.session.commit()
            return [tuple(row) for row in ranking()]

    return record


def test_best_score_comes_first(play):
    assert play(["low", "high"], [("low", "easy", 1, True), ("high", "hard", 2, True)]) == [("high", 300), ("low", 100)]


def test_score_is_the_sum_of_the_solved_challenges(play):
    attempts = [("alice", "easy", 1, True), ("alice", "medium", 2, True), ("alice", "hard", 3, False)]
    assert play(["alice"], attempts) == [("alice", 300)]


def test_on_a_tie_the_first_to_reach_the_score_is_ahead(play):
    attempts = [
        ("slow", "easy", 1, True), ("slow", "medium", 9, True),
        ("fast", "hard", 5, True),
    ]
    assert play(["slow", "fast"], attempts) == [("fast", 300), ("slow", 300)]


def test_a_wrong_flag_does_not_change_a_tie(play):
    attempts = [("first", "easy", 1, True), ("second", "easy", 2, True), ("first", "hard", 9, False)]
    assert play(["second", "first"], attempts) == [("first", 100), ("second", 100)]


def test_players_without_a_solve_are_last(play):
    assert play(["a", "b", "c"], [("c", "easy", 1, True)]) == [("c", 100), ("a", 0), ("b", 0)]


def test_page_shows_the_ranking(client, login):
    login()
    page = client.get("/classement").text
    assert "<td>1</td><td>alice</td><td>0</td>" in page
    assert 'class="me"' in page
    assert 'href="/classement"' in client.get("/").text


def test_visitor_must_log_in(client):
    assert client.get("/classement").location.startswith("/connexion")
