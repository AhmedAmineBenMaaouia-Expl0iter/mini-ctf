import pytest

from app import CATEGORIES, create_app


def test_home_shows_every_category(client):
    page = client.get("/")
    assert page.status_code == 200
    for name in CATEGORIES.values():
        assert name in page.text


def test_health(client):
    assert client.get("/health").json == {"status": "ok"}


def test_unknown_page(client):
    page = client.get("/unknown")
    assert page.status_code == 404
    assert "Page introuvable" in page.text


def test_secret_key_is_required(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        create_app()
