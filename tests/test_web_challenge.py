import importlib.util
import runpy

import pytest
import yaml
from flask import Flask

from tools.validate_challenges import REPO

SERVER = REPO / "challenges" / "librairie" / "server" / "app.py"
COMPOSE = yaml.safe_load((REPO / "docker-compose.yml").read_text(encoding="utf-8"))


@pytest.fixture
def server():
    spec = importlib.util.spec_from_file_location("librairie", SERVER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_search_finds_a_book(server):
    page = server.app.test_client().get("/?q=Germinal").text
    assert "Émile Zola" in page
    assert "Victor Hugo" not in page


def test_sql_errors_are_shown_and_escaped(server):
    page = server.app.test_client().get("/", query_string={"q": "'<b>"})
    assert page.status_code == 200
    assert "Erreur de la base de données" in page.text
    assert "<b>" not in page.text


def content(server):
    return "\n".join(server.open_database().iterdump())


def test_flag_comes_from_the_environment_and_is_not_on_the_site(server, monkeypatch):
    monkeypatch.setenv("FLAG", "flag-for-this-test")
    assert "flag-for-this-test" in content(server)
    assert "flag-for-this-test" not in server.app.test_client().get("/").text
    monkeypatch.delenv("FLAG")
    assert "flag-for-this-test" not in content(server)
    assert "configuré" in content(server)


def test_endless_query_is_stopped(server, monkeypatch):
    monkeypatch.setattr(server, "MAX_SECONDS", 0.1)
    endless = "WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n) SELECT max(x) FROM n"
    with pytest.raises(server.sqlite3.OperationalError, match="interrupted"):
        server.open_database().execute(endless).fetchall()


def test_site_started_without_docker_does_not_read_the_platform_settings(monkeypatch):
    options = {}
    monkeypatch.setattr(Flask, "run", lambda self, **kwargs: options.update(kwargs))
    runpy.run_path(str(SERVER), run_name="__main__")
    assert options == {"host": "127.0.0.1", "port": 8001, "load_dotenv": False}


def test_container_is_separate_from_the_platform():
    platform, web = COMPOSE["services"]["platform"], COMPOSE["services"]["librairie"]
    assert web["networks"] == ["librairie"]
    assert "networks" not in platform
    assert "volumes" not in web
    assert web["env_file"] == [{"path": "private/web.env", "required": False}]
    assert all(port.startswith("127.0.0.1:") for port in web["ports"] + platform["ports"])
