"""Vulnerable on purpose: the search is open to SQL injection. Run it only on this computer.

It shares nothing with the platform, and the flag comes from the FLAG environment variable.
"""

import os
import sqlite3
import time

from flask import Flask, render_template_string, request

# Shown instead of the flag when FLAG is not set, so that the challenge can still be tried.
NO_FLAG = "Bravo, la faille est trouvée. Le vrai flag n'est pas configuré sur ce serveur (variable FLAG)."

MAX_SECONDS = 2

BOOKS = [
    ("Le Comte de Monte-Cristo", "Alexandre Dumas", 12),
    ("Les Misérables", "Victor Hugo", 15),
    ("Germinal", "Émile Zola", 9),
    ("Madame Bovary", "Gustave Flaubert", 8),
    ("Le Rouge et le Noir", "Stendhal", 10),
    ("Vingt mille lieues sous les mers", "Jules Verne", 11),
]

PAGE = """<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>La librairie</title>
  <style>
    body { max-width: 45rem; margin: 2rem auto; padding: 0 1rem; font: 16px/1.5 system-ui, sans-serif; }
    input, button { padding: .5rem; font: inherit; }
    table { width: 100%; margin-top: 1rem; border-collapse: collapse; }
    th, td { padding: .5rem; border-bottom: 1px solid #ccc; text-align: left; overflow-wrap: anywhere; }
    .error { color: #b42318; }
  </style>
</head>
<body>
  <h1>La librairie</h1>
  <form>
    <label>Titre du livre <input name="q" value="{{ query }}"></label>
    <button>Chercher</button>
  </form>
  {% if error %}<p class="error">Erreur de la base de données : {{ error }}</p>{% endif %}
  <table>
    <tr><th>Titre</th><th>Auteur</th><th>Prix</th></tr>
    {% for title, author, price in books %}
    <tr><td>{{ title }}</td><td>{{ author }}</td><td>{{ price }}</td></tr>
    {% else %}
    <tr><td colspan="3">Aucun livre trouvé.</td></tr>
    {% endfor %}
  </table>
</body>
</html>"""


def open_database():
    """Each request gets its own database in memory: nothing a player does is kept."""
    database = sqlite3.connect(":memory:")
    # An endless query is stopped, so that it cannot block the site for the others.
    deadline = time.monotonic() + MAX_SECONDS
    database.set_progress_handler(lambda: time.monotonic() > deadline, 10_000)
    database.execute("CREATE TABLE livres (titre TEXT, auteur TEXT, prix INTEGER)")
    database.executemany("INSERT INTO livres VALUES (?, ?, ?)", BOOKS)
    database.execute("CREATE TABLE archives (numero INTEGER, contenu TEXT)")
    database.execute("INSERT INTO archives VALUES (1, ?)", [os.environ.get("FLAG") or NO_FLAG])
    return database


app = Flask(__name__)


@app.get("/")
def search():
    query = request.args.get("q", "")
    books, error = [], None
    database = open_database()
    try:
        sql = f"SELECT titre, auteur, prix FROM livres WHERE titre LIKE '%{query}%'"
        books = database.execute(sql).fetchall()
    except (sqlite3.Error, sqlite3.Warning) as problem:
        error = str(problem)
    finally:
        database.close()
    return render_template_string(PAGE, query=query, books=books, error=error)


if __name__ == "__main__":
    # load_dotenv=False: Flask would otherwise read the platform's .env and its SECRET_KEY.
    app.run(host="127.0.0.1", port=8001, load_dotenv=False)
