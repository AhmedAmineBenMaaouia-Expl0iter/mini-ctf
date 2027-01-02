# Mini CTF

Une petite plateforme CTF avec des challenges de Web, Crypto, Forensics et Reverse. Mini-projet du cours Approches agiles, réalisé avec Scrum en trois sprints.

> **Usage local uniquement.** Certains challenges seront vulnérables par conception. N'exposez pas ce projet sur Internet.

**État :** base du projet. Les fonctionnalités sont développées pendant les sprints.

## Démarrer

Il faut Python 3.12 et Git. Sous Windows, dans l'invite de commandes (`cmd`, pas PowerShell) :

```
git clone https://github.com/AhmedAmineBenMaaouia-Expl0iter/mini-ctf.git
cd mini-ctf
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
copy .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```

Collez la clé affichée après `SECRET_KEY=` dans `.env`, puis :

```
flask import-challenges
flask run --debug
```

Le site est sur http://localhost:5000. Sous Linux ou macOS, utilisez `source .venv/bin/activate` et `cp`.

Relancez `flask import-challenges` après chaque ajout ou modification d'un challenge.

Avec Docker, une fois `.env` rempli : `docker compose up --build`, puis `docker compose exec platform flask import-challenges` dans un second terminal.

### Challenge Web

Le challenge « La librairie » est un site vulnérable, séparé de la plateforme, sur http://127.0.0.1:8001.

- Avec Docker, `docker compose up --build` démarre aussi ce site, dans son propre conteneur. Pour ne démarrer que lui : `docker compose up --build librairie`.
- Sans Docker, dans un second terminal : `python challenges/librairie/server/app.py`. Arrêtez-le avec Ctrl+C après usage.

Son flag vient de `private/web.env` (une ligne `FLAG=...`), partagé en privé et lu par Docker. Sans Docker, définissez-le avant de lancer le site : `set FLAG=...` dans `cmd`. Si le flag manque, le site fonctionne et affiche un message de réussite à la place : la faille est trouvée, mais la plateforme n'accepte pas ce message.

## Équipe

| Membre | Rôle | GitHub |
|---|---|---|
| Ahmed | Product Owner, équipe de développement | [AhmedAmineBenMaaouia-Expl0iter](https://github.com/AhmedAmineBenMaaouia-Expl0iter) |
| Hiba | Équipe de développement | [hibahedfi03](https://github.com/hibahedfi03) |
| Sadok | Équipe de développement | [sadok77](https://github.com/sadok77) |

L'enseignant du cours est Scrum Master.

## Organisation

| Sprint | Dates | Objectif |
|---|---|---|
| 1 | 31/12 – 01/01 | Créer un compte, se connecter et consulter les challenges |
| 2 | 02/01 – 03/01 | Résoudre un challenge de chaque catégorie et gagner des points |
| 3 | 04/01 | Sécuriser, administrer et préparer la démonstration |

Validation finale le mardi 05/01/2027.

- [Tableau Jira](https://ahmedaminebenmaaouia.atlassian.net/jira/software/projects/MCTF/boards/2) (accès sur invitation)
- [Product Backlog](docs/scrum/product-backlog.md)
- [Planification des sprints](docs/scrum/sprint-plan.md)
- [Événements Scrum](docs/scrum/ceremonies.md)
- [Livrables à rendre](docs/scrum/presentation-checklist.md)
- [Travailler sur le projet](CONTRIBUTING.md)
- [Ajouter un challenge](challenges/README.md)
