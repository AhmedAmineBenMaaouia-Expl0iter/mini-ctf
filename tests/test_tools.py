import hashlib
import subprocess

import pytest
import yaml

from app import CATEGORIES
from tools import build_backlog, validate_challenges
from tools.hash_flag import hash_flag

FLAG = "CTF{" + "only-used-in-tests-1234" + "}"
VALID = {
    "title": "Test",
    "category": "crypto",
    "difficulty": "facile",
    "points": 100,
    "author": "Test",
    "description": "Test",
    "flag_sha256": "a" * 64,
}


def make(tmp_path, name="my-challenge", **changes):
    folder = tmp_path / name
    folder.mkdir()
    data = {k: v for k, v in {**VALID, **changes}.items() if v is not None}
    (folder / "challenge.yml").write_text(yaml.safe_dump(data), encoding="utf-8")
    return folder


def test_valid_challenge(tmp_path):
    assert validate_challenges.check(make(tmp_path)) == []


@pytest.mark.parametrize(("changes", "message"), [
    ({"title": None}, "missing field: title"),
    ({"title": ""}, "title must be"),
    ({"flag": "x"}, "unknown field: flag"),
    ({"category": "pwn"}, "category must be"),
    ({"category": ["web"]}, "category must be"),
    ({"difficulty": "hard"}, "difficulty must be"),
    ({"points": 10}, "points must be"),
    ({"points": True}, "points must be"),
    ({"flag_sha256": "abc"}, "flag_sha256 must be"),
    ({"url": "javascript:alert(1)"}, "url must start"),
    ({"files": "a.txt"}, "files must be"),
    ({"files": ["missing.txt"]}, "file not found"),
    ({"files": ["../challenge.yml"]}, "simple path"),
    ({"files": ["./a.txt"]}, "simple path"),
    ({"files": ["sub\\a.txt"]}, "simple path"),
    ({"files": ["a\0b"]}, "simple path"),
    ({"files": [5]}, "simple path"),
])
def test_invalid_challenge(tmp_path, changes, message):
    errors = validate_challenges.check(make(tmp_path, **changes))
    assert any(message in error for error in errors), errors


def test_bad_folder_name(tmp_path):
    assert any("folder name" in e for e in validate_challenges.check(make(tmp_path, "Bad Name")))


def test_main_reports_failure(tmp_path):
    subprocess.run(["git", "init", "-q", tmp_path], check=True)
    (tmp_path / "empty").mkdir()
    assert validate_challenges.main(tmp_path, tmp_path) == 1


def test_plain_flags_are_found_everywhere_except_ignored_files(tmp_path):
    subprocess.run(["git", "init", "-q", tmp_path], check=True)
    (tmp_path / ".gitignore").write_text("private/")
    for name in ("docker-compose.yml", "challenges/_draft/notes.md", "private/web.env"):
        file = tmp_path / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(f"FLAG={FLAG}")
    found = validate_challenges.find_plain_flags(tmp_path)
    assert found == ["challenges/_draft/notes.md", "docker-compose.yml"]


def test_categories_match_the_app():
    assert set(CATEGORIES) == validate_challenges.CATEGORIES


def test_hash_flag():
    assert hash_flag(FLAG) == hashlib.sha256(FLAG.encode()).hexdigest()
    with pytest.raises(ValueError, match="at least 16"):
        hash_flag("CTF{short}")


def test_backlog_is_valid():
    assert build_backlog.load()["sprints"]


def test_jira_csv(tmp_path):
    path = tmp_path / "jira.csv"
    build_backlog.write_jira_csv(build_backlog.load(), path)
    assert "US01 - Inscription" in path.read_text(encoding="utf-8-sig")
