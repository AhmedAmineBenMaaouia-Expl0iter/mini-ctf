import pytest

from app import create_app


@pytest.fixture
def app():
    return create_app({
        "TESTING": True,
        "SECRET_KEY": "test",
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
    })


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def register(client):
    def send(username="alice", password="correct-horse", confirm=None):
        data = {"username": username, "password": password, "confirm": confirm or password}
        return client.post("/inscription", data=data)

    return send


@pytest.fixture
def login(client, register):
    def send(username="alice", password="correct-horse", url="/connexion"):
        return client.post(url, data={"username": username, "password": password})

    register()
    return send
