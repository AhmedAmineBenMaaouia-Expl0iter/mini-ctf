import pytest


def test_page_shows_the_challenge(client, login, add_challenge):
    add_challenge(files=["message.txt"], description="Read <this>.", url="http://localhost:8001", hint="Secret hint")
    login()
    assert 'href="/challenges/old-cipher"' in client.get("/challenges").text
    page = client.get("/challenges/old-cipher").text
    for text in ("Old cipher", "Crypto", "100 points", "Read &lt;this&gt;.", "message.txt", "http://localhost:8001"):
        assert text in page
    assert '<a href="/challenges/old-cipher/files/message.txt">message.txt</a>' in page
    assert "a" * 64 not in page
    assert "Secret hint" not in page


def test_file_download(client, login, add_challenge):
    add_challenge(files=["message.txt"])
    login()
    response = client.get("/challenges/old-cipher/files/message.txt")
    assert response.text == "content of message.txt"
    assert response.headers["Content-Disposition"] == "attachment; filename=message.txt"


@pytest.mark.parametrize("name", [
    "unlisted.txt", "../challenge.yml", "..%2Fchallenge.yml", "..%5Cchallenge.yml", "%2Fetc%2Fpasswd",
])
def test_no_other_file_can_be_downloaded(client, login, add_challenge, tmp_path, name):
    add_challenge(files=["message.txt"])
    (tmp_path / "old-cipher" / "files" / "unlisted.txt").write_text("private")
    login()
    assert client.get(f"/challenges/old-cipher/files/{name}", follow_redirects=True).status_code == 404


@pytest.mark.parametrize("path", ["/challenges/unknown", "/challenges/unknown/files/a.txt"])
def test_unknown_challenge(client, login, path):
    login()
    response = client.get(path)
    assert response.status_code == 404
    assert "Page introuvable" in response.text


@pytest.mark.parametrize("path", ["/challenges/old-cipher", "/challenges/old-cipher/files/message.txt"])
def test_visitor_must_log_in(client, add_challenge, path):
    add_challenge(files=["message.txt"])
    assert client.get(path).location.startswith("/connexion")
