from app.models import Challenge


def challenges(app):
    with app.app_context():
        return Challenge.query.order_by(Challenge.slug).all()


def test_import_reads_every_field(app, add_challenge):
    result = add_challenge(files=["message.txt"], hint="Count the letters.", url="http://localhost:8001")
    assert result.exit_code == 0
    assert "1 added, 0 updated, 0 invalid." in result.output
    [challenge] = challenges(app)
    assert challenge.slug == "old-cipher"
    assert (challenge.title, challenge.category, challenge.points) == ("Old cipher", "crypto", 100)
    assert (challenge.files, challenge.hint) == (["message.txt"], "Count the letters.")
    assert challenge.url == "http://localhost:8001"


def test_second_import_updates_without_duplicate(app, add_challenge):
    add_challenge(hint="Old hint", files=["message.txt"])
    result = add_challenge(title="New title", points=200)
    assert "0 added, 1 updated, 0 invalid." in result.output
    [challenge] = challenges(app)
    assert (challenge.title, challenge.points) == ("New title", 200)
    assert (challenge.hint, challenge.files) == (None, [])


def test_invalid_file_is_named_and_does_not_block_the_others(app, add_challenge):
    add_challenge("broken", points=5)
    result = add_challenge("valid")
    assert result.exit_code == 1
    assert "broken/challenge.yml: points must be a whole number" in result.output
    assert [c.slug for c in challenges(app)] == ["valid"]


def test_unreadable_value_does_not_stop_the_import(app, add_challenge, tmp_path):
    (tmp_path / "broken").mkdir()
    (tmp_path / "broken" / "challenge.yml").write_text("title: 2026-02-30")
    result = add_challenge("valid")
    assert result.exit_code == 1
    assert "broken/challenge.yml: challenge.yml cannot be read" in result.output
    assert [c.slug for c in challenges(app)] == ["valid"]


def test_template_folder_is_ignored(app, add_challenge):
    assert "0 added" in add_challenge("_exemple").output
    assert challenges(app) == []
