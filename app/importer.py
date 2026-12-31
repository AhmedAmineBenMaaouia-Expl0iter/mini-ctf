from pathlib import Path

import click
import yaml
from flask import current_app
from flask.cli import with_appcontext

from app import db
from app.models import Challenge
from tools.validate_challenges import check


@click.command("import-challenges")
@with_appcontext
def import_command():
    """Add or update the challenges from their challenge.yml files."""
    root = Path(current_app.config["CHALLENGES_DIR"])
    folders = sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith(("_", ".")))
    added = updated = invalid = 0
    for folder in folders:
        errors = check(folder)
        if errors:
            invalid += 1
            for error in errors:
                click.echo(f"{folder.name}/challenge.yml: {error}", err=True)
            continue
        data = yaml.safe_load((folder / "challenge.yml").read_text(encoding="utf-8"))
        challenge = Challenge.query.filter_by(slug=folder.name).first()
        if challenge:
            updated += 1
        else:
            added += 1
            challenge = Challenge(slug=folder.name)
            db.session.add(challenge)
        # Optional fields removed from the file must also be cleared in the database.
        for name, value in {"hint": None, "url": None, "files": [], **data}.items():
            setattr(challenge, name, value)
    db.session.commit()
    click.echo(f"{added} added, {updated} updated, {invalid} invalid.")
    if invalid:
        raise SystemExit(1)
