"""Check every challenges/<slug>/challenge.yml and look for plain flags in the whole repository.

Folders starting with _ are templates or drafts: only the flag search covers them.
"""

import re
import subprocess
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
ROOT = REPO / "challenges"
CATEGORIES = {"web", "crypto", "forensics", "reverse"}
DIFFICULTIES = {"facile", "moyen", "difficile"}
REQUIRED = {"title", "category", "difficulty", "points", "author", "description", "flag_sha256"}
OPTIONAL = {"hint", "files", "url"}
PLAIN_FLAG = re.compile(rb"CTF\{[\x21-\x7a]{16,}\}")


def text(value):
    return isinstance(value, str) and bool(value.strip())


def check(folder):
    """Return the list of problems in one challenge folder."""
    path = folder / "challenge.yml"
    if not path.is_file():
        return ["challenge.yml is missing"]
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (yaml.YAMLError, ValueError, KeyError, RecursionError) as error:
        return [f"challenge.yml cannot be read: {error}"]
    if not isinstance(data, dict):
        return ["challenge.yml must contain fields"]

    errors = [f"missing field: {name}" for name in sorted(REQUIRED - data.keys())]
    errors += [f"unknown field: {name}" for name in sorted(map(str, data.keys() - REQUIRED - OPTIONAL))]
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", folder.name):
        errors.append("folder name must use lowercase letters, digits and hyphens")
    for name in ("title", "author", "description", "hint", "url"):
        if name in data and not text(data[name]):
            errors.append(f"{name} must be a non-empty text")
    if text(data.get("url")) and not re.match(r"https?://", data["url"]):
        errors.append("url must start with http:// or https://")
    if "category" in data and data["category"] not in sorted(CATEGORIES):
        errors.append(f"category must be one of {', '.join(sorted(CATEGORIES))}")
    if "difficulty" in data and data["difficulty"] not in sorted(DIFFICULTIES):
        errors.append(f"difficulty must be one of {', '.join(sorted(DIFFICULTIES))}")
    if "points" in data and (type(data["points"]) is not int or not 50 <= data["points"] <= 500):
        errors.append("points must be a whole number from 50 to 500")
    if "flag_sha256" in data and not (
        isinstance(data["flag_sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", data["flag_sha256"])
    ):
        errors.append("flag_sha256 must be 64 lowercase hexadecimal characters")

    files = data.get("files", [])
    if not isinstance(files, list):
        errors.append("files must be a list")
        files = []
    allowed = (folder / "files").resolve()
    for name in files:
        if not text(name) or re.search(r'[\\:\0]', name) or any(p in ("", ".", "..") for p in name.split("/")):
            errors.append(f"file name must be a simple path such as data/message.txt: {name!r}")
        elif not (allowed / name).resolve().is_relative_to(allowed) or not (allowed / name).is_file():
            errors.append(f"file not found in files/: {name}")
    return errors


def find_plain_flags(repo):
    """Return the files, tracked or not yet added, that contain a readable flag. Ignored files are skipped."""
    command = ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"]
    output = subprocess.run(command, cwd=repo, check=True, capture_output=True).stdout.decode()
    names = sorted(set(filter(None, output.split("\0"))))
    return [n for n in names if (repo / n).is_file() and PLAIN_FLAG.search((repo / n).read_bytes())]


def main(root=ROOT, repo=REPO):
    folders = sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith(("_", ".")))
    failed = False
    for name in find_plain_flags(repo):
        failed = True
        print(f"plain flag found in {name}")
    for folder in folders:
        for error in check(folder):
            failed = True
            print(f"{folder.name}: {error}")
    if not failed:
        print(f"{len(folders)} challenge(s) valid.")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
