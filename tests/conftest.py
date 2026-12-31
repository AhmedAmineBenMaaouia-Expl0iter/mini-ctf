import pytest
import yaml

from app import create_app


@pytest.fixture
def app(tmp_path):
    return create_app({
        "TESTING": True,
        "SECRET_KEY": "test",
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
        "CHALLENGES_DIR": tmp_path,
    })


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def add_challenge(app, tmp_path):
    """Write a challenge folder, then run the import command."""

    def add(slug="old-cipher", files=(), **fields):
        data = {
            "title": "Old cipher",
            "category": "crypto",
            "difficulty": "facile",
            "points": 100,
            "author": "Test",
            "description": "Read the message.",
            "flag_sha256": "a" * 64,
            **fields,
        }
        folder = tmp_path / slug
        (folder / "files").mkdir(parents=True, exist_ok=True)
        for name in files:
            (folder / "files" / name).write_text(f"content of {name}")
            data.setdefault("files", []).append(name)
        (folder / "challenge.yml").write_text(yaml.safe_dump(data), encoding="utf-8")
        return app.test_cli_runner().invoke(args=["import-challenges"])

    return add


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
